"""One AiC-D axis: status, bounded absolute moves and stops.

Positions are in encoder pulses (500 per turn at the factory
resolution). Every move has an end: the driver only gets absolute
targets inside the soft limits, never "run until told to stop".
"""

from __future__ import annotations

import logging
import time
from dataclasses import dataclass
from typing import Callable

from aic_driver import modbus
from aic_driver.connection import Connection

logger = logging.getLogger(__name__)

# A driver finishing a move refuses start coils (exception 4); this is how
# long, and how often, a start is tried again.
start_retry_s = 1.0
start_retry_pause_s = 0.02

# ``Axis.steer``. The speed is set when a move starts and never changed
# during it: speed changes (0x0004) mixed with overrides carried both
# axes far past their targets on 2026-12-16 (up to 2435 pulses with
# every target within 600; issue #31), while overrides alone ended
# exactly on the target. The start profile ramps at ``steer_accel_pps2``.
steer_start_pps = 20
steer_accel_pps2 = 1000
# A move started this recently counts as moving even if a status read
# just before the start says the axis rests.
steer_start_grace_s = 0.2

monitor_address = 0x03E7
monitor_count = 16
profile_address = 0x0002
max_speed_address = 0x0004
target_address = 0x0008

# 0x03F2: bits 0-10 alarms, 12 EEPROM, 13 emergency stop.
fault_mask = 0x37FF
emergency_stop_bit = 13
# 0x03F6 outputs.
alarm_output_bit = 0
in_position_bit = 1
servo_on_bit = 4


@dataclass(frozen=True)
class Profile:
    """Speed profile for a move.

    Attributes:
        start_pps: Start speed, pulses per second.
        max_pps: Top speed, pulses per second.
        accel_ms: Ramp-up time in ms.
        decel_ms: Ramp-down time in ms.
    """

    start_pps: int = 100
    max_pps: int = 250
    accel_ms: int = 200
    decel_ms: int = 200

    def registers(self) -> list[int]:
        """Return the six words for holding 0x0002-0x0007."""
        return (
            modbus.split32(self.start_pps)
            + modbus.split32(self.max_pps)
            + [self.accel_ms, self.decel_ms]
        )


@dataclass(frozen=True)
class Status:
    """One read of the monitor block 0x03E7-0x03F6."""

    commanded: int
    encoder: int
    commanded_speed: int
    encoder_speed: int
    state_bits: int
    limit_bits: int
    output_bits: int

    @property
    def fault(self) -> int:
        """Alarm and emergency-stop bits of 0x03F2; 0 means none."""
        return self.state_bits & fault_mask

    @property
    def servo_on(self) -> bool:
        return bool(self.output_bits >> servo_on_bit & 1)

    @property
    def in_position(self) -> bool:
        return bool(self.output_bits >> in_position_bit & 1)

    @property
    def moving(self) -> bool:
        return self.commanded_speed != 0 or self.encoder_speed != 0

    @property
    def following_error(self) -> int:
        """Encoder minus commanded position, in pulses."""
        return self.encoder - self.commanded


class AxisError(Exception):
    """The axis refused a command: fault, servo off or soft limit."""


class Axis:
    """One AiC-D driver reached through one ``Connection``.

    Args:
        connection: The box's connection; opened by the caller.
        soft_min: Lowest allowed target, pulses.
        soft_max: Highest allowed target, pulses.
        max_speed_pps: Highest speed any profile may ask for.
        name: Label for messages, such as ``"x"``.
    """

    def __init__(
        self,
        connection: Connection,
        soft_min: int,
        soft_max: int,
        max_speed_pps: int = 500,
        name: str = "axis",
    ) -> None:
        if soft_min >= soft_max:
            raise ValueError("soft_min must be below soft_max")
        self.connection = connection
        self.soft_min = soft_min
        self.soft_max = soft_max
        self.max_speed_pps = max_speed_pps
        self.name = name
        # Target last written to 0x0008, or None before the first move.
        self.loaded_target: int | None = None
        self._started_at = 0.0
        # Top speed of the move ``steer`` last started, pulses per second.
        self.move_speed = 0
        # (target, profile) written by ``steer`` for a start the driver
        # refused; the next try sends only the coil.
        self._start_pending: tuple[int, Profile] | None = None

    def status(self, quick: bool = False) -> Status:
        """Read the monitor block (retried once after a drop).

        Args:
            quick: Never reconnect (``Connection.read``).
        """
        payload = self.connection.read(
            modbus.read_input, monitor_address, monitor_count, quick=quick
        )
        w = modbus.words(payload)
        return Status(
            commanded=modbus.int32(w[1], w[2]),
            encoder=modbus.int32(w[3], w[4]),
            commanded_speed=modbus.int32(w[5], w[6]),
            encoder_speed=modbus.int32(w[7], w[8]),
            state_bits=w[11],
            limit_bits=w[12],
            output_bits=w[15],
        )

    def move_to(self, target: int, profile: Profile = Profile()) -> None:
        """Start an absolute move to ``target`` and return at once.

        If the axis is already moving, the target of the running move
        is replaced with position override (coil 0x001C), which keeps
        the motor going without a stop. A second absolute-move command
        would be ignored by the driver. If the running move reaches its
        old target just before the override arrives, the driver ignores
        the override and the axis stops at the old target; check
        ``status()`` and call again.

        A lost answer is not repeated (see ``Connection.write``): the
        motor then finishes whichever target it last accepted.

        Raises:
            AxisError: On a target outside the soft limits, a speed
                above the limit, a fault, or the servo off. Nothing is
                sent in these cases.
            ConnectionLost: If the box cannot be reached.
        """
        coil = self.prepare_move(target, profile)
        if coil is not None:
            self.start_move(coil)

    def prepare_move(
        self,
        target: int,
        profile: Profile = Profile(),
        now: Status | None = None,
    ) -> int | None:
        """Load ``target`` (and the profile) without starting the move.

        Split from ``start_move`` so that two axes can be prepared one
        after the other and then started together. Writing the target
        register does not change a running move: in stage 1 a new target
        plus an absolute-move coil sent while moving was ignored, so
        only the override coil changes it.

        A status read costs one exchange, a third of a control cycle, so
        a caller that has just read the status may pass it as ``now``.
        Such a status can be a few tens of ms old, so the axis counts as
        at rest only if it also stands at the target loaded last. When
        in doubt the override coil is chosen: at rest the driver refuses
        it and ``start_move`` falls back to the absolute move, whereas an
        absolute move sent while moving would be ignored.

        Args:
            target: Absolute target, pulses.
            profile: Speed profile, written only when starting from rest.
            now: A recent status of this axis; read here if None.

        Returns:
            The coil that starts the move, or None if nothing needs
            sending: the target is the one loaded last and the axis is
            still on its way there or already rests on it.

        Raises:
            AxisError: As for ``move_to``; nothing is sent then.
            ConnectionLost: If the box cannot be reached.
        """
        self.check_target(target)
        if not 0 < profile.start_pps <= profile.max_pps <= self.max_speed_pps:
            raise AxisError(f"{self.name}: profile speed outside the limit")
        if now is None:
            now = self.status()
        self._check_ready(now)
        at_rest = not now.moving and (
            self.loaded_target is None or now.commanded == self.loaded_target
        )
        if target == self.loaded_target and (
            now.moving or now.commanded == target
        ):
            return None
        node = self.connection.node
        self._start_pending = None
        if at_rest:
            self.connection.write(
                modbus.build_write_registers(
                    node, profile_address, profile.registers()
                )
            )
        self.connection.write(
            modbus.build_write_registers(
                node, target_address, modbus.split32(target)
            )
        )
        self.loaded_target = target
        if at_rest:
            return modbus.coil_abs_move
        return modbus.coil_position_override

    def start_move(self, coil: int, retry_s: float = start_retry_s) -> None:
        """Send the start coil returned by ``prepare_move``.

        A move can end between ``prepare_move`` and this call. While the
        driver finishes a move it refuses both the override and the
        absolute-move coil with exception 4 and does nothing (bench,
        2026-12-15). A refused coil was not executed, so the
        absolute-move coil is sent again until the driver takes it: the
        new target is already loaded.

        Args:
            coil: The coil from ``prepare_move``.
            retry_s: How long to keep trying; 0 tries once, for a
                caller that will try again on its next cycle.

        Raises:
            ConnectionLost: If the box cannot be reached or the answer
                was lost; the move may or may not have started.
            modbus.ModbusError: If the driver still refuses after
                ``retry_s``.
        """
        if coil not in (modbus.coil_abs_move, modbus.coil_position_override):
            raise ValueError(f"0x{coil:04X} does not start a move")
        node = self.connection.node
        deadline = time.monotonic() + retry_s
        while True:
            try:
                self.connection.write(modbus.build_write_coil(node, coil))
                return
            except modbus.ModbusError as error:
                busy = error.code == modbus.exception_device_failure
                if not busy or time.monotonic() > deadline:
                    raise
            if coil != modbus.coil_abs_move:
                logger.info("%s: move ending, restarting it", self.name)
            coil = modbus.coil_abs_move
            time.sleep(start_retry_pause_s)

    def steer(self, target: int, speed_pps: int, now: Status) -> None:
        """Head for ``target`` at ``speed_pps`` and return at once.

        For a caller that calls every control cycle with a fresh ``now``
        and a target that may change each time (``TwoAxis.track``). At
        rest it starts an absolute move at ``speed_pps``; while moving it
        changes only the target, with a position override, and
        ``speed_pps`` is ignored (see ``steer_start_pps``). Every call
        leaves the axis in a move with an end: if calls stop, the axis
        stops at the last target by itself.

        A start the driver refuses because it is finishing a move
        (exception 4) is not waited for: the next call sends the coil
        again. Profile and target go out in one write (holding
        0x0002-0x0009 are contiguous), so a start costs two exchanges,
        not three: three, plus the status read, often took a cycle past
        50 ms (bench, 2026-12-16).

        Args:
            target: Absolute target, pulses, inside the soft limits.
            speed_pps: Speed of a move started now; at least
                ``steer_start_pps``.
            now: A status of this axis read this cycle.

        Raises:
            AxisError: On a target outside the soft limits, a speed above
                the limit, a fault or the servo off; nothing is sent.
            ConnectionLost: If the box cannot be reached.
        """
        self.check_target(target)
        self._check_ready(now)
        speed = max(steer_start_pps, abs(speed_pps))
        if speed > self.max_speed_pps:
            raise AxisError(f"{self.name}: speed {speed} too high")
        recent = time.monotonic() - self._started_at < steer_start_grace_s
        if now.commanded_speed or recent:
            if target == self.loaded_target:
                return
            self._load_target(target)
            if self._try_start(modbus.coil_position_override):
                return
            # Refused: the move had just ended. Start a new one.
        elif target == now.commanded:
            self.loaded_target = target
            return
        accel_ms = round((speed - steer_start_pps) * 1000 / steer_accel_pps2)
        profile = Profile(
            steer_start_pps,
            max(speed, steer_start_pps + 1),
            max(1, accel_ms),
            max(1, round(speed * 1000 / steer_accel_pps2)),
        )
        if self._start_pending != (target, profile):
            self.connection.write_repeatable(
                modbus.build_write_registers(
                    self.connection.node,
                    profile_address,
                    profile.registers() + modbus.split32(target),
                )
            )
        if self._try_start(modbus.coil_abs_move):
            self.loaded_target = target
            self.move_speed = profile.max_pps
            self._start_pending = None
        else:
            self.loaded_target = None  # Still finishing; next call.
            self._start_pending = (target, profile)

    def stop(self, immediate: bool = False, quick: bool = False) -> None:
        """Stop the axis; safe to repeat, so it is retried after a drop.

        Args:
            immediate: Use the immediate stop (0x0016) instead of the
                decelerating stop (0x0017).
            quick: Never reconnect (``Connection.write_repeatable``).
        """
        coil = (
            modbus.coil_immediate_stop if immediate else modbus.coil_slow_stop
        )
        self.connection.write_repeatable(
            modbus.build_write_coil(self.connection.node, coil), quick=quick
        )

    def wait_settled(
        self,
        target: int,
        timeout_s: float,
        poll_s: float = 0.05,
        on_poll: Callable[[], None] | None = None,
    ) -> Status:
        """Poll until the axis rests at ``target`` with In-position.

        Args:
            target: The position the axis should rest at.
            timeout_s: How long to wait.
            poll_s: Pause between reads.
            on_poll: Called after every read, for example to feed a
                watchdog while waiting.

        Raises:
            AxisError: On a fault while waiting (the axis is stopped).
            TimeoutError: If it does not settle in time (stopped).
        """
        deadline = time.monotonic() + timeout_s
        while True:
            now = self.status()
            if on_poll is not None:
                on_poll()
            if now.fault:
                self.stop()
                raise AxisError(f"{self.name}: fault 0x{now.fault:04X}")
            if (
                now.commanded == target
                and now.commanded_speed == 0
                and now.in_position
            ):
                return now
            if time.monotonic() > deadline:
                self.stop()
                raise TimeoutError(f"{self.name}: not settled at {target}")
            time.sleep(poll_s)

    def check_target(self, target: int) -> None:
        """Raise ``AxisError`` if ``target`` is outside the soft limits."""
        if not self.soft_min <= target <= self.soft_max:
            raise AxisError(
                f"{self.name}: target {target} outside "
                f"{self.soft_min}..{self.soft_max}"
            )

    def _load_target(self, target: int) -> None:
        self._start_pending = None
        self.connection.write_repeatable(
            modbus.build_write_registers(
                self.connection.node, target_address, modbus.split32(target)
            )
        )
        self.loaded_target = target

    def _try_start(self, coil: int) -> bool:
        # A refused start (exception 4) was not executed. A repeated
        # start is harmless: the target is the same.
        try:
            self.connection.write_repeatable(
                modbus.build_write_coil(self.connection.node, coil)
            )
        except modbus.ModbusError as error:
            if error.code != modbus.exception_device_failure:
                raise
            return False
        self._started_at = time.monotonic()
        return True

    def _check_ready(self, now: Status) -> None:
        if now.fault:
            raise AxisError(f"{self.name}: fault 0x{now.fault:04X}")
        if not now.servo_on:
            raise AxisError(f"{self.name}: servo is off")
