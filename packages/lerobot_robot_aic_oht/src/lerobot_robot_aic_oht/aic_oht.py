"""LeRobot ``Robot`` for the two-axis OHT, on top of ``aic_driver``.

Actions and observations are ``x.pos`` and ``z.pos`` in mm. Every limit
lives here, so a policy, a teleoperator and a replay pass the same
checks: the soft limits, the largest step per action and the start
check on the first action. ``aic_driver`` adds its own soft limit in
pulses and the watchdog that stops both axes when actions stop coming.
With ``home_x`` and ``home_z`` on, ``connect`` first homes X, then Z,
at their -Limit sensors.
"""

from __future__ import annotations

import logging
import math
import sys
import time
from functools import cached_property

from aic_driver import Connection, TwoAxis
from lerobot.lerobot_types import RobotAction, RobotObservation
from lerobot.robots.robot import Robot
from lerobot.utils.decorators import (
    check_if_already_connected,
    check_if_not_connected,
)

from .config_aic_oht import AicOHTConfig, x_home_settings, z_home_settings

logger = logging.getLogger(__name__)

axis_names = ("x", "z")
# After an interrupt, how long to wait for commanded speed 0 on both axes.
stop_confirm_s = 1.0
stop_poll_s = 0.02


class StartPoseError(ValueError):
    """The first action after connecting is too far from the OHT."""


class AicOHT(Robot):
    """The OHT as a position-action LeRobot robot.

    Observation and action: ``x.pos`` and ``z.pos``, absolute positions
    in mm from each driver's zero; a homed axis (``home_x``,
    ``home_z``) has its zero at its -Limit sensor. ``send_action`` returns at once; the motors run to
    the target on their own.
    """

    config_class = AicOHTConfig
    name = "aic_oht"

    def __init__(self, config: AicOHTConfig):
        super().__init__(config)
        self.config = config
        self.oht: TwoAxis | None = None
        self._first_action = True
        self._last_command_mm: dict[str, float] = {}
        self._last_sent_pulses: tuple[int, int] | None = None
        self._trips_at_last_move = 0
        self.last_interrupt_stop_s: float | None = None

    # -- features -------------------------------------------------------

    @cached_property
    def observation_features(self) -> dict[str, type]:
        return {f"{axis}.pos": float for axis in axis_names}

    @cached_property
    def action_features(self) -> dict[str, type]:
        return {f"{axis}.pos": float for axis in axis_names}

    # -- life cycle -----------------------------------------------------

    @property
    def is_connected(self) -> bool:
        return self.oht is not None

    @property
    def is_calibrated(self) -> bool:
        # The encoders count from the driver's zero; nothing to calibrate.
        return True

    def calibrate(self) -> None:
        """Nothing to do: positions are read from the drivers' encoders."""

    def configure(self) -> None:
        """Nothing to do: limits are applied in :meth:`send_action`."""

    @check_if_already_connected
    def connect(self, calibrate: bool = True) -> None:
        """Open both boxes and home the axes that ``home_x`` and
        ``home_z`` turn on.

        With both off nothing moves. A homed axis runs the driver's limit
        home search toward -Limit (about 10 mm/s) and ends parked at its
        settings' ``position_set``; X goes first, then Z, and the other
        axis stays put meanwhile.

        Args:
            calibrate: Ignored; kept for the ``Robot`` interface.

        Raises:
            aic_driver.BoxBusy: If another program holds a box.
            aic_driver.ConnectionLost: If a box cannot be reached.
            aic_driver.AxisError: If an axis' stored home settings
                differ from ``x_home_settings`` or ``z_home_settings``
                (that axis does not move) or a search fails; the boxes
                are closed again.
            TimeoutError: If a search exceeds ``home_timeout_s``.
        """
        config = self.config
        # TwoAxis builds X first, then Z. Taking the ports in that order
        # keeps them apart even when both boxes share an address.
        endpoints = [(config.x_ip, config.x_port), (config.z_ip, config.z_port)]

        def connection_factory(host: str, node: int) -> Connection:
            expected_host, port = endpoints.pop(0)
            if host != expected_host:
                raise ValueError(f"expected {expected_host}, got {host}")
            return Connection(host, node, port=port)

        oht = TwoAxis(
            config.x_ip,
            config.z_ip,
            soft_limit=self._pulses(config.soft_limit_mm),
            node=config.node,
            watchdog_s=config.watchdog_s,
            connection_factory=connection_factory,
            x_range=self._pulses_range("x"),
            z_range=self._pulses_range("z"),
        )
        oht.open()
        homes = [
            (axis, settings)
            for axis, settings, wanted in (
                ("x", x_home_settings, config.home_x),
                ("z", z_home_settings, config.home_z),
            )
            if wanted
        ]
        try:
            for axis, settings in homes:
                oht.home(axis, settings, config.home_timeout_s)
        except BaseException:
            oht.close()
            raise
        self.oht = oht
        self._last_command_mm = self._measured_mm()
        self._last_sent_pulses = None
        self._first_action = True
        logger.info("%s connected at %s", self, self._last_command_mm)

    @check_if_not_connected
    def disconnect(self) -> None:
        """Let the last target finish, then close both boxes.

        Called while an exception propagates, such as Ctrl-C reaching the
        ``finally`` of ``lerobot-replay``, it instead sends an immediate
        stop and waits for commanded speed 0 on both axes before closing.

        A replay ends with its last action, so closing at once would cut
        the final move short. If the axes do not settle within
        ``disconnect_settle_s`` they are stopped. If the watchdog has
        already stopped them, the target will not be reached: no wait.
        """
        assert self.oht is not None
        failing = sys.exc_info()[0] is not None
        if failing:
            self._stop_on_interrupt(sys.exc_info()[0].__name__)
        # In "track" mode the next action restarts axes the watchdog has
        # stopped, so an old trip says nothing about whether they run.
        stopped = (
            self.config.motion == "move"
            and self.oht.watchdog_trips > self._trips_at_last_move
        )
        # Even if the stop failed: a box that does not answer would make
        # the settle wait for its 20 s connect retry (issue #31).
        interrupted = failing or self.last_interrupt_stop_s is not None
        try:
            if self._last_sent_pulses is not None and not (
                stopped or interrupted
            ):
                x, z = self._last_sent_pulses
                settle = (
                    self.oht.settle_at
                    if self.config.motion == "track"
                    else self.oht.wait_settled
                )
                try:
                    settle(x, z, self.config.disconnect_settle_s)
                except Exception as error:
                    logger.warning("%s: not settled (%s), stopped", self, error)
        finally:
            self.oht.close()
            self.oht = None
        logger.info("%s disconnected", self)

    # -- observation ----------------------------------------------------

    @check_if_not_connected
    def get_observation(self) -> RobotObservation:
        """Read both encoders.

        Returns:
            ``{"x.pos": mm, "z.pos": mm}``.
        """
        return {
            f"{axis}.pos": value for axis, value in self._measured_mm().items()
        }

    # -- action ---------------------------------------------------------

    @check_if_not_connected
    def send_action(self, action: RobotAction) -> RobotAction:
        """Clip a target and start both axes towards it.

        Order: start check on the first action, soft-limit clip, step
        clip against the previous command, then the drivers. With
        ``motion="track"`` every action goes to ``TwoAxis.track``, which
        sets the speed of both axes and returns at once. With
        ``motion="move"`` it is one ``TwoAxis.move_to``, and a target
        equal to the last one sent only tells the watchdog the caller is
        still there.

        Args:
            action: ``x.pos`` and ``z.pos`` targets in mm.

        Returns:
            The target actually sent, in mm.

        Raises:
            StartPoseError: If the first action is more than
                ``max_step_mm`` from the measured position; nothing is
                sent.
            KeyError: If an axis key is missing.
            ValueError: If a target is not a finite number.
        """
        assert self.oht is not None
        target = {axis: float(action[f"{axis}.pos"]) for axis in axis_names}
        if not all(math.isfinite(value) for value in target.values()):
            raise ValueError(f"non-finite target: {target}")

        if self._first_action:
            self._check_start(target)

        step = self.config.max_step_mm
        sent = {}
        for axis in axis_names:
            low, high = self._range_mm(axis)
            value = min(high, max(low, target[axis]))
            last = self._last_command_mm[axis]
            sent[axis] = min(last + step, max(last - step, value))

        pulses = (self._pulses(sent["x"]), self._pulses(sent["z"]))
        if self.config.motion == "track":
            if pulses != self._last_sent_pulses:
                self._trips_at_last_move = self.oht.watchdog_trips
            self.oht.track(*pulses)
            self._last_sent_pulses = pulses
        elif pulses == self._last_sent_pulses:
            self.oht.keep_moving()
        else:
            self.oht.move_to(*pulses)
            self._last_sent_pulses = pulses
            self._trips_at_last_move = self.oht.watchdog_trips
        self._first_action = False
        self._last_command_mm = sent
        return {f"{axis}.pos": value for axis, value in sent.items()}

    # -- helpers --------------------------------------------------------

    def _stop_on_interrupt(self, reason: str) -> None:
        assert self.oht is not None
        started = time.monotonic()
        try:
            self.oht.stop(immediate=True, quick=True)
            while time.monotonic() - started < stop_confirm_s:
                statuses = self.oht.status(quick=True)
                if all(s.commanded_speed == 0 for s in statuses):
                    self.last_interrupt_stop_s = time.monotonic() - started
                    logger.warning(
                        "%s: %s, stopped: commanded speed 0 after %.2f s",
                        self,
                        reason,
                        self.last_interrupt_stop_s,
                    )
                    return
                time.sleep(stop_poll_s)
            logger.warning(
                "%s: %s, commanded speed not 0 within %.1f s",
                self,
                reason,
                stop_confirm_s,
            )
        except Exception as error:
            logger.warning("%s: stop after %s failed: %s", self, reason, error)

    def _pulses(self, mm: float) -> int:
        return round(mm * self.config.pulses_per_mm)

    def _range_mm(self, axis: str) -> tuple[float, float]:
        config = self.config
        if axis == "x" and config.home_x:
            return config.x_min_mm, config.x_max_mm
        if axis == "z" and config.home_z:
            return config.z_min_mm, config.z_max_mm
        return -config.soft_limit_mm, config.soft_limit_mm

    def _pulses_range(self, axis: str) -> tuple[int, int]:
        low, high = self._range_mm(axis)
        return self._pulses(low), self._pulses(high)

    def _measured_mm(self) -> dict[str, float]:
        assert self.oht is not None
        x, z = self.oht.status()
        per_mm = self.config.pulses_per_mm
        return {"x": x.encoder / per_mm, "z": z.encoder / per_mm}

    def _check_start(self, target: dict[str, float]) -> None:
        measured = self._measured_mm()
        for axis in axis_names:
            gap = abs(target[axis] - measured[axis])
            if gap > self.config.max_step_mm:
                raise StartPoseError(
                    f"first {axis}.pos target {target[axis]:.2f} mm is "
                    f"{gap:.2f} mm from the measured {measured[axis]:.2f} mm "
                    f"(limit {self.config.max_step_mm:.2f} mm); nothing sent"
                )
