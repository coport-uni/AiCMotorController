"""Terminal keyboard teleoperator for the two-axis OHT.

Keys are read from standard input, not from an input device, so the
teleoperator works in an SSH session, a Windows console and from a pipe
alike. One key press moves one axis target by the current step; the
output is an absolute target in the ``aic_oht`` action format (mm), and
the robot class applies every limit. Modelled on the ``ur7e_keyboard``
teleoperator of LerobotUR7eAgent.
"""

from __future__ import annotations

import logging
import os
import sys
import threading
import time
from typing import Any

from aic_driver import Connection, TwoAxis
from aic_driver.two_axis import default_watchdog_s
from lerobot.lerobot_types import RobotAction
from lerobot.teleoperators.teleoperator import Teleoperator
from lerobot.utils.decorators import (
    check_if_already_connected,
    check_if_not_connected,
)

from .config_aic_oht_keyboard import AicOHTKeyboardConfig, step_choices_mm

logger = logging.getLogger(__name__)

axis_names = ("x", "z")
# AiC-D position targets are signed 32-bit pulse counts.
int32_range = (-(2**31), 2**31 - 1)
# Key -> (axis, direction). Z + is up when the hoist is mounted so that
# its encoder counts up while lifting.
axis_keys = {
    "d": ("x", 1),
    "a": ("x", -1),
    "w": ("z", 1),
    "s": ("z", -1),
}
step_down_key = "["
step_up_key = "]"

help_text = (
    """aic_oht_keyboard: a/d X -/+   w/s Z +/-   [ / ] step   Ctrl-C quit"""
)

read_chunk_bytes = 64
poll_s = 0.05


class AicOHTKeyboard(Teleoperator):
    """Absolute ``x.pos`` / ``z.pos`` targets driven by key presses."""

    config_class = AicOHTKeyboardConfig
    name = "aic_oht_keyboard"

    def __init__(self, config: AicOHTKeyboardConfig):
        super().__init__(config)
        self.config = config
        self.step_mm = config.step_mm
        self.target_mm: dict[str, float] | None = None
        self._keys: list[str] = []
        self._keys_lock = threading.Lock()
        self._reader: threading.Thread | None = None
        self._stop = threading.Event()
        self._saved_tty: list | None = None
        self._connected = False

    @property
    def action_features(self) -> dict:
        return {f"{axis}.pos": float for axis in axis_names}

    @property
    def feedback_features(self) -> dict:
        return {}

    @property
    def is_connected(self) -> bool:
        return self._connected

    @property
    def is_calibrated(self) -> bool:
        return True

    def calibrate(self) -> None:
        """Nothing to calibrate for a keyboard."""

    def configure(self) -> None:
        """Nothing to configure."""

    @check_if_already_connected
    def connect(self, calibrate: bool = True) -> None:
        """Read the OHT position once and start listening for keys.

        The start position is measured, so the first action equals where
        the OHT already is; with ``home_at_start`` the axes without a
        start point are first moved to 0, and an axis with one
        (``x_start_mm``, ``z_start_mm``) starts there.
        ``lerobot-teleoperate`` connects the
        teleoperator before the robot, and each box takes one client at
        a time, so the boxes are opened, read and closed here.

        Args:
            calibrate: Ignored; kept for the ``Teleoperator`` interface.

        Raises:
            aic_driver.ConnectionLost: If a box cannot be reached.
            ValueError: If homing is asked and an axis is farther than
                ``home_max_mm`` from 0 (nothing moved).
            TimeoutError: If homing did not settle (both axes stopped).
        """
        if self.config.home_at_start:
            self.target_mm = self._home_mm()
        else:
            self.target_mm = self._measure_mm()
        for axis, start_mm in self._start_points().items():
            self.target_mm[axis] = start_mm
        self._start_reader()
        self._connected = True
        print(help_text, file=sys.stderr, flush=True)
        logger.info("%s start position %s mm", self, self.target_mm)

    @check_if_not_connected
    def get_action(self) -> RobotAction:
        """Apply the keys pressed since the last call.

        Returns:
            Absolute ``x.pos`` and ``z.pos`` targets in mm.
        """
        with self._keys_lock:
            keys, self._keys = self._keys, []
        for key in keys:
            self._apply(key)
        assert self.target_mm is not None
        return {f"{axis}.pos": self.target_mm[axis] for axis in axis_names}

    def send_feedback(self, feedback: dict[str, Any]) -> None:
        """Re-anchor the targets on a robot observation, if given.

        ``lerobot-teleoperate`` in LeRobot 0.7.0 does not call this for
        this robot; other callers may.
        """
        if self.target_mm is None:
            return
        for axis in axis_names:
            if f"{axis}.pos" in feedback:
                self.target_mm[axis] = float(feedback[f"{axis}.pos"])

    def feed(self, text: str) -> None:
        """Queue key presses, as the input reader does.

        Args:
            text: Characters, one key each.
        """
        with self._keys_lock:
            self._keys.extend(text.lower())

    @check_if_not_connected
    def disconnect(self) -> None:
        """Stop listening and restore the terminal."""
        self._stop.set()
        if self._saved_tty is not None:
            import termios

            termios.tcsetattr(
                sys.stdin.fileno(), termios.TCSADRAIN, self._saved_tty
            )
            self._saved_tty = None
        self._connected = False

    # -- internals ----------------------------------------------------

    def _start_points(self) -> dict[str, float]:
        config = self.config
        start_mm = {"x": config.x_start_mm, "z": config.z_start_mm}
        return {axis: mm for axis, mm in start_mm.items() if mm is not None}

    def _open_oht(self, soft_limit: int, watchdog_s: float) -> TwoAxis:
        config = self.config
        # An axis with a start point is never moved here and may stand
        # anywhere in its stroke, so it gets the widest range a target
        # can have.
        started = self._start_points()
        x_range = int32_range if "x" in started else None
        z_range = int32_range if "z" in started else None
        endpoints = [(config.x_ip, config.x_port), (config.z_ip, config.z_port)]

        def connection_factory(host: str, node: int) -> Connection:
            expected_host, port = endpoints.pop(0)
            if host != expected_host:
                raise ValueError(f"expected {expected_host}, got {host}")
            return Connection(host, node, port=port)

        return TwoAxis(
            config.x_ip,
            config.z_ip,
            soft_limit=soft_limit,
            node=config.node,
            watchdog_s=watchdog_s,
            connection_factory=connection_factory,
            x_range=x_range,
            z_range=z_range,
        )

    def _measure_mm(self) -> dict[str, float]:
        with self._open_oht(soft_limit=1, watchdog_s=0) as oht:
            x, z = oht.status()
        per_mm = self.config.pulses_per_mm
        return {"x": x.encoder / per_mm, "z": z.encoder / per_mm}

    def _home_mm(self) -> dict[str, float]:
        config = self.config
        limit = round(config.home_max_mm * config.pulses_per_mm)
        started = self._start_points()
        homed = tuple(axis for axis in axis_names if axis not in started)
        if not homed:
            logger.info("%s: both axes have start points, none homed", self)
            return dict(started)
        # The watchdog stops both axes if this process hangs mid-move.
        with self._open_oht(limit, default_watchdog_s) as oht:
            x, z = oht.status()
            far = [
                f"{axis} at {now.encoder / config.pulses_per_mm:.2f} mm"
                for axis, now in zip(axis_names, (x, z))
                if axis in homed and abs(now.encoder) > limit
            ]
            if far:
                raise ValueError(
                    f"{self}: not homing, {', '.join(far)} is beyond "
                    f"home_max_mm {config.home_max_mm}"
                )
            print(
                f"{self}: homing {', '.join(homed)} to 0",
                file=sys.stderr,
                flush=True,
            )
            # An axis left out of homing is held where it already is.
            x_goal = 0 if "x" in homed else x.commanded
            z_goal = 0 if "z" in homed else z.commanded
            try:
                oht.settle_at(x_goal, z_goal, config.home_timeout_s)
            except BaseException:
                oht.stop(immediate=True)
                raise
        logger.info("%s homed %s", self, homed)
        measured = (x, z)
        return {
            axis: 0.0 if axis in homed else now.encoder / config.pulses_per_mm
            for axis, now in zip(axis_names, measured)
        }

    def _apply(self, key: str) -> None:
        assert self.target_mm is not None
        if key in axis_keys:
            axis, direction = axis_keys[key]
            self.target_mm[axis] += direction * self.step_mm
        elif key in (step_down_key, step_up_key):
            position = step_choices_mm.index(self.step_mm)
            position += 1 if key == step_up_key else -1
            position = min(len(step_choices_mm) - 1, max(0, position))
            self.step_mm = step_choices_mm[position]
            print(f"step {self.step_mm} mm", file=sys.stderr, flush=True)

    def _start_reader(self) -> None:
        try:
            fd = sys.stdin.fileno()
        except (AttributeError, OSError, ValueError):
            logger.warning("%s: no standard input; use feed()", self)
            return
        console = os.isatty(fd)
        if console and os.name != "nt":
            import termios
            import tty

            self._saved_tty = termios.tcgetattr(fd)
            # cbreak, not raw: Ctrl-C still raises KeyboardInterrupt.
            tty.setcbreak(fd)
        self._stop.clear()
        if console and os.name == "nt":
            target = self._read_windows_console
        else:
            target = self._read_stream
        self._reader = threading.Thread(
            target=target, args=(fd,), name="keyboard", daemon=True
        )
        self._reader.start()

    def _read_stream(self, fd: int) -> None:
        # A terminal or a pipe. Windows cannot select on a pipe, so there
        # the read blocks; the thread is a daemon and ends with the
        # program or at the end of the input.
        if os.name != "nt":
            import select

            while not self._stop.is_set():
                ready, _, _ = select.select([fd], [], [], poll_s)
                if ready and not self._read_once(fd):
                    return
            return
        while not self._stop.is_set():
            if not self._read_once(fd):
                return

    def _read_once(self, fd: int) -> bool:
        data = os.read(fd, read_chunk_bytes)
        if not data:
            return False
        self.feed(data.decode(errors="ignore"))
        return True

    def _read_windows_console(self, fd: int) -> None:
        import msvcrt

        while not self._stop.is_set():
            if msvcrt.kbhit():
                self.feed(msvcrt.getwch())
            else:
                time.sleep(poll_s / 5)
