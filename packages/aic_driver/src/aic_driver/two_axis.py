"""Two axes, each behind its own sLAN_all box, used as one machine."""

from __future__ import annotations

import logging
import threading
import time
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
        if self.watchdog_s > 0 and self._watchdog_thread is None:
            self._stop_watchdog.clear()
            self._watchdog_thread = threading.Thread(
                target=self._watchdog_loop,
                name="aic-watchdog",
                daemon=True,
            )
            self._watchdog_thread.start()

    def close(self) -> None:
        """Stop the watchdog and close both connections."""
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

    def status(self) -> tuple[Status, Status]:
        """Read both axes at the same time, one thread per box.

        Raises:
            ConnectionLost: If a box cannot be reached.
        """
        results: dict[str, Status] = {}

        def read(axis: Axis) -> None:
            results[axis.name] = axis.status()

        errors = self._on_both(read)
        if errors:
            raise errors[0]
        return results[self.x.name], results[self.z.name]

    def move_to(
        self, x_target: int, z_target: int, profile: Profile = Profile()
    ) -> None:
        """Start both moves at the same moment.

        Both targets are checked first, then both axes are loaded at the
        same time, and only then are the two start coils sent together,
        one thread per box. Starting them one after the other would start
        Z about four exchanges (about 240 ms) after X; loading them one
        after the other made every call about 0.2 s longer (stage 4).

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
        try:
            targets = {self.x.name: x_target, self.z.name: z_target}
            coils: dict[str, int] = {}

            def prepare(axis: Axis) -> None:
                coils[axis.name] = axis.prepare_move(
                    targets[axis.name], profile
                )

            errors = self._on_both(prepare)
            if errors:
                raise errors[0]
            self._arm()
            self._start_together(coils[self.x.name], coils[self.z.name])
        except Exception:
            self._stop_after_failure()
            raise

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

    def stop(self, immediate: bool = False) -> None:
        """Stop both axes at the same moment, even if one of them fails.

        One stop after the other delayed the second axis by one exchange
        (about 60 ms), which on the 20:37 bench run put the watchdog
        stop at 0.59 s, past the 0.5 s criterion.
        """
        with self._watchdog_lock:
            self._armed = False
        errors = self._on_both(lambda axis: axis.stop(immediate))
        if errors:
            raise errors[0]

    # -- internals ----------------------------------------------------

    def _arm(self) -> None:
        with self._watchdog_lock:
            self._armed = True
            self._last_command = time.monotonic()

    def _start_together(self, x_coil: int, z_coil: int) -> None:
        coils = {self.x.name: x_coil, self.z.name: z_coil}
        errors = self._on_both(lambda axis: axis.start_move(coils[axis.name]))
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
            self.stop()
        except Exception as error:
            logger.warning("stop after a failed move also failed: %s", error)

    def _both_at_rest(self) -> bool:
        try:
            return not any(s.moving for s in self.status())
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
                self.stop(immediate=True)
            except Exception as error:  # Keep the thread alive.
                logger.warning("watchdog stop failed: %s", error)
