"""Two axes, each behind its own sLAN_all box, used as one machine."""

from __future__ import annotations

import logging
import threading
import time
from collections import deque
from typing import Callable

from aic_driver.axis import Axis, Profile, Status
from aic_driver.connection import Connection

logger = logging.getLogger(__name__)

# The plan asks for both axes to be still within 0.5 s once the watchdog
# fires. The decelerating stop missed that (0.52-0.60 s on the bench,
# 2026-12-15), so the watchdog uses the immediate stop (under 0.25 s in
# stage 1, servo stays on); the user chose this while the shafts are
# bare. Revisit once the hoist carries a load.
default_watchdog_s = 0.25
watchdog_poll_s = 0.02
# How old a status may be for move_to to use it instead of reading
# again. A LeRobot loop reads the observation just before each action;
# reusing that read saves one exchange (about 15 ms) per cycle.
status_reuse_s = 0.1

# ``track``: a move starts at feedforward (the change of the target per
# second) plus ``track_gain`` times the remaining error, towards an
# absolute target ``track_lead_s`` at that speed beyond the caller's
# target. The lead is refreshed with an override once less than half of
# it is left. If calls stop, an axis stops at most one lead beyond the
# last target (bench probe 2026-12-16: exactly on its loaded target).
# The speed is not changed during a move (see ``axis.steer_start_pps``).
# A move whose speed is far from the wanted one (a key pressed while the
# axis crept, a replay speeding up) gets a decelerating stop and starts
# again at the wanted speed, at most every ``track_restart_gap_s``.
track_gain = 4.0
track_lead_s = 0.3
track_lead_margin = 10
# When the target stops changing the axis heads for it directly, at
# least this fast so that a small remaining error ends soon.
track_finish_min_pps = 50
# Feedforward is the change of the target over this window: one frame
# alone jumps when key presses arrive two at a time (2026-12-16).
track_feedforward_window_s = 0.3
track_restart_min_pps = 50
track_restart_ratio = 0.4
track_restart_gap_s = 0.5
settle_poll_s = 0.05


class TwoAxis:
    """The OHT's X (travel) and Z (hoist) axes.

    Each axis has its own box and connection, so a drop-out on one box
    does not hold up the other.

    A watchdog guards every move: if the caller neither starts a new
    move nor calls ``keep_moving`` or ``wait_settled`` for
    ``watchdog_s`` seconds, both axes get an immediate stop. A program
    that hangs or loses its SSH session therefore cannot leave the OHT
    running to its last target.

    Args:
        x_host: IP address of the X axis box.
        z_host: IP address of the Z axis box.
        soft_limit: Allowed targets are ``-soft_limit..soft_limit``
            pulses around the zero of each driver.
        node: Modbus node of both drivers.
        watchdog_s: Quiet time before the watchdog stops both axes; 0
            or less turns it off.
        connection_factory: Builds one ``Connection`` from a host and a
            node; replaceable in tests.
    """

    def __init__(
        self,
        x_host: str,
        z_host: str,
        soft_limit: int = 2000,
        node: int = 1,
        watchdog_s: float = default_watchdog_s,
        connection_factory: Callable[[str, int], Connection] = Connection,
    ) -> None:
        self.x = Axis(
            connection_factory(x_host, node),
            -soft_limit,
            soft_limit,
            name="x",
        )
        self.z = Axis(
            connection_factory(z_host, node),
            -soft_limit,
            soft_limit,
            name="z",
        )
        self.watchdog_s = watchdog_s
        self.watchdog_trips = 0
        self.last_watchdog_at: float | None = None
        self._last_command = time.monotonic()
        self._armed = False
        self._last_status: tuple[Status, Status] | None = None
        self._last_status_at = 0.0
        self._track_history: dict[str, deque[tuple[float, int]]] = {}
        self._restarted_at: dict[str, float] = {}
        # Axes stopped for a restart; nothing is sent until they rest, as
        # an override could cancel the stop.
        self._stopping: set[str] = set()
        self._watchdog_lock = threading.Lock()
        self._stop_watchdog = threading.Event()
        self._watchdog_thread: threading.Thread | None = None

    @property
    def axes(self) -> tuple[Axis, Axis]:
        return (self.x, self.z)

    def open(self) -> None:
        """Open both connections (each retries for up to 20 s)."""
        for axis in self.axes:
            axis.connection.open()
            axis.loaded_target = None
        self._last_status = None
        self._track_history = {}
        self._restarted_at = {}
        self._stopping = set()
        if self.watchdog_s > 0 and self._watchdog_thread is None:
            self._stop_watchdog.clear()
            self._watchdog_thread = threading.Thread(
                target=self._watchdog_loop,
                name="aic-watchdog",
                daemon=True,
            )
            self._watchdog_thread.start()

    def close(self) -> None:
        """Stop the watchdog and close both connections.

        A move under way runs on to its target: every move has an end.
        """
        self._stop_watchdog.set()
        thread = self._watchdog_thread
        if thread is not None and thread is not threading.current_thread():
            thread.join(timeout=2.0)
        self._watchdog_thread = None
        for axis in self.axes:
            axis.connection.close()

    def __enter__(self) -> TwoAxis:
        self.open()
        return self

    def __exit__(self, *exc_info: object) -> None:
        self.close()

    def status(self, quick: bool = False) -> tuple[Status, Status]:
        """Read both axes at the same time, one thread per box.

        Args:
            quick: Never reconnect (``Connection.read``).

        Raises:
            ConnectionLost: If a box cannot be reached.
        """
        results: dict[str, Status] = {}

        def read(axis: Axis) -> None:
            results[axis.name] = axis.status(quick=quick)

        errors = self._on_both(read)
        if errors:
            raise errors[0]
        statuses = results[self.x.name], results[self.z.name]
        self._last_status = statuses
        self._last_status_at = time.monotonic()
        return statuses

    def move_to(
        self, x_target: int, z_target: int, profile: Profile = Profile()
    ) -> None:
        """Start both moves at the same moment.

        Both targets are checked first, then both axes are loaded at the
        same time, and only then are the two start coils sent together,
        one thread per box. Starting them one after the other would start
        Z about four exchanges (about 240 ms) after X; loading them one
        after the other made every call about 0.2 s longer (stage 4).

        A status read by ``status`` less than ``status_reuse_s`` ago is
        used instead of a new read, once. An axis whose target has not
        changed is sent nothing.

        If anything fails after loading has begun, both axes are sent a
        decelerating stop before the error is raised.

        Raises:
            AxisError: If either target is outside its soft limit, or
                an axis has a fault or its servo off; nothing is
                started then.
            ConnectionLost: If a box cannot be reached.
        """
        self.x.check_target(x_target)
        self.z.check_target(z_target)
        recent = self._take_recent_status()
        try:
            targets = {self.x.name: x_target, self.z.name: z_target}
            coils: dict[str, int | None] = {}

            def prepare(axis: Axis) -> None:
                now = None if recent is None else recent[axis.name]
                coils[axis.name] = axis.prepare_move(
                    targets[axis.name], profile, now
                )

            errors = self._on_both(prepare)
            if errors:
                raise errors[0]
            self._arm()
            self._start_together(coils[self.x.name], coils[self.z.name])
        except Exception:
            self._stop_after_failure()
            raise

    def track(self, x_target: int, z_target: int) -> None:
        """Steer both axes towards targets that change every cycle.

        For a caller that sends a new position every cycle, such as a
        LeRobot replay or teleoperator. The AiC-D cannot follow small
        absolute moves sent one after the other: it decelerates and
        finishes each, and refuses new starts while it finishes (bench,
        2026-12-15). So each axis is given an absolute target a short
        lead ahead, which it never reaches while calls keep coming, and
        the speed of each move is set when it starts, from the change of
        the target since the last call (feedforward) plus ``track_gain``
        times the remaining error. Once the target stops changing the
        axis heads for it directly and stops on it.

        Every move has an end: if calls stop, an axis stops at most one
        lead beyond the last target the caller gave, even when its box
        no longer answers. The watchdog stops both axes sooner.

        Returns at once: nothing here waits for the driver. Uses the
        status ``status`` read less than ``status_reuse_s`` ago, if any.

        Raises:
            AxisError: If a target is outside its soft limit, or an axis
                has a fault or its servo off; both axes are stopped.
            ConnectionLost: If a box cannot be reached.
        """
        self.x.check_target(x_target)
        self.z.check_target(z_target)
        recent = self._take_recent_status()
        if recent is None:
            x_now, z_now = self.status()
            self._last_status = None
            recent = {self.x.name: x_now, self.z.name: z_now}
        targets = {self.x.name: x_target, self.z.name: z_target}
        moment = time.monotonic()
        self._arm()
        try:
            errors = self._on_both(
                lambda axis: self._track_axis(
                    axis, targets[axis.name], recent[axis.name], moment
                )
            )
            if errors:
                raise errors[0]
        except Exception:
            self._stop_after_failure()
            raise

    def settle_at(
        self, x_target: int, z_target: int, timeout_s: float
    ) -> tuple[Status, Status]:
        """Keep tracking fixed targets until both axes rest on them.

        Raises:
            AxisError: On a fault (both axes are stopped).
            TimeoutError: If an axis does not settle in time (stopped).
        """
        deadline = time.monotonic() + timeout_s
        while True:
            x_now, z_now = self.status()
            if all(
                now.commanded == target
                and now.commanded_speed == 0
                and now.in_position
                for now, target in ((x_now, x_target), (z_now, z_target))
            ):
                with self._watchdog_lock:
                    self._armed = False
                return x_now, z_now
            if time.monotonic() > deadline:
                self._stop_after_failure()
                raise TimeoutError(f"not settled at {x_target}, {z_target}")
            self.track(x_target, z_target)
            time.sleep(settle_poll_s)

    def keep_moving(self) -> None:
        """Tell the watchdog the caller is still in charge."""
        with self._watchdog_lock:
            self._last_command = time.monotonic()

    def wait_settled(
        self, x_target: int, z_target: int, timeout_s: float
    ) -> tuple[Status, Status]:
        """Wait until both axes rest at their targets.

        Waiting counts as being in charge, so the watchdog stays quiet.
        Once both have settled the watchdog is disarmed.

        Raises:
            AxisError: On a fault (both axes are stopped).
            TimeoutError: If an axis does not settle in time (stopped).
        """
        results = []
        try:
            for axis, target in ((self.x, x_target), (self.z, z_target)):
                self.keep_moving()
                results.append(
                    axis.wait_settled(
                        target, timeout_s, on_poll=self.keep_moving
                    )
                )
        except Exception:
            self._stop_after_failure()
            raise
        with self._watchdog_lock:
            self._armed = False
        return results[0], results[1]

    def stop(self, immediate: bool = False, quick: bool = False) -> None:
        """Stop both axes at the same moment, even if one of them fails.

        One stop after the other delayed the second axis by one exchange
        (about 60 ms), which on the 20:37 bench run put the watchdog
        stop at 0.59 s, past the 0.5 s criterion.

        Args:
            immediate: Immediate instead of decelerating stop.
            quick: Never reconnect, so a box that does not answer fails
                within about 0.5 s instead of after the 20 s connect
                retry. Used for every stop after a failure.
        """
        with self._watchdog_lock:
            self._armed = False
        errors = self._on_both(lambda axis: axis.stop(immediate, quick))
        if errors:
            raise errors[0]

    # -- internals ----------------------------------------------------

    def _arm(self) -> None:
        with self._watchdog_lock:
            self._armed = True
            self._last_command = time.monotonic()

    def _track_axis(
        self, axis: Axis, target: int, now: Status, moment: float
    ) -> None:
        if axis.name in self._stopping:
            if now.commanded_speed:
                return
            self._stopping.discard(axis.name)
        history = self._track_history.setdefault(axis.name, deque())
        history.append((moment, target))
        while len(history) > 2 and moment - history[1][0] >= (
            track_feedforward_window_s
        ):
            history.popleft()
        feedforward = 0.0
        oldest_at, oldest = history[0]
        if moment - oldest_at > 0 and any(t != target for _, t in history):
            feedforward = (target - oldest) / (moment - oldest_at)
        error = target - now.commanded
        wanted = feedforward + track_gain * error
        limit = axis.max_speed_pps
        if feedforward == 0:
            speed = min(limit, max(track_finish_min_pps, abs(wanted)))
            axis.steer(target, round(speed), now)
            return
        speed = min(limit, abs(wanted))
        direction = 1 if wanted > 0 else -1
        if now.commanded_speed and self._restart_due(axis, speed, moment):
            axis.stop()
            self._stopping.add(axis.name)
            return
        lead = speed * track_lead_s + track_lead_margin
        loaded = axis.loaded_target
        if loaded is not None:
            ahead = (loaded - target) * direction
            if lead / 2 <= ahead <= 2 * lead:
                axis.steer(loaded, round(speed), now)
                return
        goal = target + direction * round(lead)
        goal = max(axis.soft_min, min(axis.soft_max, goal))
        axis.steer(goal, round(speed), now)

    def _restart_due(self, axis: Axis, speed: float, moment: float) -> bool:
        mismatch = abs(speed - axis.move_speed)
        if mismatch < max(
            track_restart_min_pps, track_restart_ratio * axis.move_speed
        ):
            return False
        if moment - self._restarted_at.get(axis.name, 0.0) < (
            track_restart_gap_s
        ):
            return False
        self._restarted_at[axis.name] = moment
        logger.info(
            "%s: move at %d pps, %d wanted: restarting",
            axis.name,
            axis.move_speed,
            speed,
        )
        return True

    def _take_recent_status(self) -> dict[str, Status] | None:
        # Taken once: after a move starts the old status no longer
        # describes the axes.
        statuses, self._last_status = self._last_status, None
        if statuses is None:
            return None
        if time.monotonic() - self._last_status_at > status_reuse_s:
            return None
        return {self.x.name: statuses[0], self.z.name: statuses[1]}

    def _start_together(self, x_coil: int | None, z_coil: int | None) -> None:
        coils = {self.x.name: x_coil, self.z.name: z_coil}

        def start(axis: Axis) -> None:
            coil = coils[axis.name]
            if coil is not None:
                axis.start_move(coil)

        errors = self._on_both(start)
        if errors:
            raise errors[0]

    def _on_both(self, action: Callable[[Axis], None]) -> list[Exception]:
        """Run ``action`` on both axes at once, one thread per box."""
        barrier = threading.Barrier(2)
        errors: list[Exception] = []

        def run(axis: Axis) -> None:
            try:
                barrier.wait(timeout=2.0)
                action(axis)
            except Exception as error:
                errors.append(error)

        threads = [
            threading.Thread(target=run, args=(axis,)) for axis in self.axes
        ]
        for thread in threads:
            thread.start()
        for thread in threads:
            thread.join()
        return errors

    def _stop_after_failure(self) -> None:
        try:
            self.stop(quick=True)
        except Exception as error:
            logger.warning("stop after a failed move also failed: %s", error)

    def _both_at_rest(self) -> bool:
        try:
            return not any(s.moving for s in self.status(quick=True))
        except Exception as error:  # Unknown: stop to be safe.
            logger.warning("watchdog: status read failed: %s", error)
            return False

    def _watchdog_loop(self) -> None:
        while not self._stop_watchdog.wait(watchdog_poll_s):
            with self._watchdog_lock:
                quiet = time.monotonic() - self._last_command
                fire = self._armed and quiet > self.watchdog_s
                if fire:
                    self._armed = False
            if not fire:
                continue
            if self._both_at_rest():
                # The move ended before the caller went quiet; a stop
                # would do nothing but log a warning (stage 3 bench run).
                logger.debug("watchdog: quiet, but both axes at rest")
                continue
            self.watchdog_trips += 1
            self.last_watchdog_at = time.monotonic()
            logger.warning(
                "watchdog: no command for %.2f s, stopping both axes", quiet
            )
            try:
                self.stop(immediate=True, quick=True)
            except Exception as error:  # Keep the thread alive.
                logger.warning("watchdog stop failed: %s", error)
