"""One TCP connection to one sLAN_all box, built to survive drop-outs.

SLAN_2 refuses or ignores new connections for about 8 s after it has
been idle for 6 minutes or more (issue #18), and any box can drop a
connection when a cable is pulled. This class hides both from the
caller where that is safe:

- Connecting retries for up to ``connect_budget_s`` seconds, and the
  connection counts as open only after a monitor read is answered.
- A read whose answer does not come is sent once more on the same
  connection, then once more after reconnecting. A box sometimes drops
  one answer, for example right after a speed change during a move
  (issue #31); resending costs one timeout, reconnecting more.
- A write is never sent twice. The box may have executed it before the
  answer was lost, and a repeated motion command could move the motor
  again. A failed write closes the connection and raises
  ``ConnectionLost``; the next call reconnects.
- A quick exchange (``quick=True``), used for stops after a failure,
  never reconnects and waits at most ``quick_lock_wait_s`` for another
  thread's exchange: a box whose cable was pulled kept refusing new
  connections for over 20 s (issue #31), and a stop that waited for it
  left the program hanging. Such a box still runs to its last target.
- While open, a background thread reads the box every
  ``keepalive_s`` seconds when nothing else has, so the link does not
  go idle long enough to drop out.

Only one connection per box is possible: a second one is refused by
the box itself.
"""

from __future__ import annotations

import logging
import socket
import threading
import time
from typing import Callable

from aic_driver import modbus

logger = logging.getLogger(__name__)

default_port = 4001
# Measured 2026-12-15: SLAN_2 needed up to 8.8 s after 10 min idle.
default_connect_budget_s = 20.0
# A busy box refuses a second client, but Windows reports the refusal
# only after about 2.05 s of SYN retries (measured 2026-12-15); a
# shorter attempt would time out first and hide the refusal.
default_connect_attempt_s = 3.0
default_retry_pause_s = 0.5
# Measured with Nodelay on: one monitor read takes median 15 ms, max
# 113 ms in 2387 reads (2026-12-16). A lost answer costs this long.
default_response_timeout_s = 0.2
# Drop-outs appeared after 6 min idle and never after 5 min.
default_keepalive_s = 30.0
# One exchange with its resend takes at most two response timeouts.
quick_lock_wait_s = 2 * default_response_timeout_s + 0.1

probe_address = 0x03E7  # First monitor word; answered by every AiC-D.


class ConnectionLost(ConnectionError):
    """The box could not be reached within the retry budget."""


class BoxBusy(ConnectionLost):
    """The box kept refusing the connection.

    A box takes one TCP client at a time and refuses the rest (stage 1,
    2026-12-15): either another program holds it, or its network cable
    was pulled and the box still holds the old connection (issue #31).
    """


class Connection:
    """A Modbus RTU over TCP link to one sLAN_all box.

    Thread safe: one lock serialises every exchange, including the
    keep-alive reads.

    Args:
        host: The box's IP address.
        node: Modbus node number of the driver behind the box.
        port: TCP port of the box (TCP server mode).
        connect_budget_s: How long to keep retrying a connect.
        connect_attempt_s: Timeout of one TCP connect attempt.
        response_timeout_s: How long to wait for one answer.
        keepalive_s: Idle time after which the keep-alive reads; 0 or
            less turns the keep-alive off.
        clock: Time source, replaceable in tests.
        sleep: Sleep function, replaceable in tests.
    """

    def __init__(
        self,
        host: str,
        node: int = 1,
        port: int = default_port,
        connect_budget_s: float = default_connect_budget_s,
        connect_attempt_s: float = default_connect_attempt_s,
        response_timeout_s: float = default_response_timeout_s,
        keepalive_s: float = default_keepalive_s,
        clock: Callable[[], float] = time.monotonic,
        sleep: Callable[[float], None] = time.sleep,
    ) -> None:
        self.host = host
        self.node = node
        self.port = port
        self.connect_budget_s = connect_budget_s
        self.connect_attempt_s = connect_attempt_s
        self.response_timeout_s = response_timeout_s
        self.keepalive_s = keepalive_s
        self._clock = clock
        self._sleep = sleep
        self._sock: socket.socket | None = None
        self._lock = threading.RLock()
        self._last_exchange = clock()
        self._stop_keepalive = threading.Event()
        self._keepalive_thread: threading.Thread | None = None
        self.reconnect_count = 0
        self.resend_count = 0

    # -- life cycle ---------------------------------------------------

    def open(self) -> None:
        """Connect, retrying for up to ``connect_budget_s``.

        Raises:
            ConnectionLost: If no answered connection was made in time.
        """
        with self._lock:
            self._connect_with_retry()
        if self.keepalive_s > 0 and self._keepalive_thread is None:
            self._stop_keepalive.clear()
            self._keepalive_thread = threading.Thread(
                target=self._keepalive_loop,
                name=f"aic-keepalive-{self.host}",
                daemon=True,
            )
            self._keepalive_thread.start()

    def close(self) -> None:
        """Stop the keep-alive and close the socket."""
        self._stop_keepalive.set()
        thread = self._keepalive_thread
        if thread is not None and thread is not threading.current_thread():
            thread.join(timeout=2.0)
        self._keepalive_thread = None
        with self._lock:
            self._drop()

    @property
    def is_open(self) -> bool:
        """True while a socket is held."""
        return self._sock is not None

    def __enter__(self) -> Connection:
        self.open()
        return self

    def __exit__(self, *exc_info: object) -> None:
        self.close()

    # -- exchanges ----------------------------------------------------

    def read(
        self, function: int, address: int, count: int, quick: bool = False
    ) -> bytes:
        """Read and return the payload, retrying once after a drop.

        Args:
            function: Modbus read function code.
            address: First register.
            count: Number of registers.
            quick: Never reconnect; see the module notes.

        Raises:
            ConnectionLost: If the box cannot be reached.
            modbus.ModbusError: If the box answers with an error.
        """
        request = modbus.build_read(self.node, function, address, count)
        if quick:
            return self._exchange_quick(request)
        with self._lock:
            try:
                return self._exchange_resending(request)
            except (OSError, _NoAnswer) as first:
                logger.warning(
                    "%s: read failed (%s), reconnecting", self.host, first
                )
                self._drop()
                self._connect_with_retry()
                self.reconnect_count += 1
                try:
                    return self._exchange(request)
                except (OSError, _NoAnswer) as second:
                    self._drop()
                    raise ConnectionLost(
                        f"{self.host}: read failed again ({second})"
                    ) from second

    def write(self, request: bytes) -> None:
        """Send one write request without ever repeating it.

        If the connection is closed it is opened first (with retry):
        nothing has been sent yet, so that is safe.

        Raises:
            ConnectionLost: If the box cannot be reached, or the answer
                was lost; then the write may or may not have happened.
            modbus.ModbusError: If the box answers with an error.
        """
        with self._lock:
            if self._sock is None:
                self._connect_with_retry()
                self.reconnect_count += 1
            try:
                self._exchange(request)
            except (OSError, _NoAnswer) as error:
                self._drop()
                raise ConnectionLost(
                    f"{self.host}: write lost ({error}); not repeated"
                ) from error

    def write_repeatable(self, request: bytes, quick: bool = False) -> None:
        """Send a write that is safe to repeat, such as a stop.

        Unlike ``write``, a lost answer leads to a reconnect and one
        more try.

        Args:
            request: The Modbus write frame.
            quick: Never reconnect; see the module notes.

        Raises:
            ConnectionLost: If the box cannot be reached.
            modbus.ModbusError: If the box answers with an error.
        """
        if quick:
            self._exchange_quick(request)
            return
        with self._lock:
            if self._sock is not None:
                try:
                    self._exchange_resending(request)
                    return
                except (OSError, _NoAnswer) as first:
                    logger.warning(
                        "%s: %s, reconnecting and sending again",
                        self.host,
                        first,
                    )
                    self._drop()
            self.write(request)

    # -- internals ----------------------------------------------------

    def _exchange_quick(self, request: bytes) -> bytes:
        # Only for requests that may run twice (reads, stops).
        if not self._lock.acquire(timeout=quick_lock_wait_s):
            raise ConnectionLost(f"{self.host}: busy reconnecting")
        try:
            if self._sock is None:
                raise ConnectionLost(f"{self.host}: not connected")
            try:
                return self._exchange_resending(request)
            except (OSError, _NoAnswer) as error:
                self._drop()
                raise ConnectionLost(
                    f"{self.host}: no answer ({error})"
                ) from error
        finally:
            self._lock.release()

    def _connect_with_retry(self) -> None:
        self._drop()
        deadline = self._clock() + self.connect_budget_s
        attempt = 0
        last_error: Exception | None = None
        while True:
            attempt += 1
            started = self._clock()
            try:
                self._sock = self._open_socket()
                self._exchange(
                    modbus.build_read(
                        self.node, modbus.read_input, probe_address, 1
                    )
                )
                if attempt > 1:
                    logger.info(
                        "%s: connected on attempt %d", self.host, attempt
                    )
                return
            except (OSError, _NoAnswer, modbus.ModbusError) as error:
                last_error = error
                self._drop()
                logger.info(
                    "%s: connect attempt %d failed after %.2f s: %s",
                    self.host,
                    attempt,
                    self._clock() - started,
                    error,
                )
            if self._clock() >= deadline:
                if isinstance(last_error, ConnectionRefusedError):
                    raise BoxBusy(
                        f"{self.host}: connection refused for "
                        f"{self.connect_budget_s:.0f} s; another program "
                        "holds this box, or its cable was pulled and the "
                        "box still holds the old connection"
                    )
                raise ConnectionLost(
                    f"{self.host}: no connection within "
                    f"{self.connect_budget_s:.0f} s ({last_error})"
                )
            self._sleep(default_retry_pause_s)

    def _open_socket(self) -> socket.socket:
        sock = socket.create_connection(
            (self.host, self.port), timeout=self.connect_attempt_s
        )
        sock.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
        return sock

    def _drop(self) -> None:
        if self._sock is not None:
            try:
                self._sock.close()
            except OSError:
                pass
            self._sock = None

    def _exchange(self, request: bytes) -> bytes:
        if self._sock is None:
            raise _NoAnswer("not connected")
        self._discard_stale_bytes()
        self._sock.settimeout(self.response_timeout_s)
        self._sock.sendall(request)
        answer = self._receive(request)
        self._last_exchange = self._clock()
        return modbus.check_answer(request, answer)

    def _exchange_resending(self, request: bytes) -> bytes:
        # Only for requests that may run twice. A late answer to the
        # first try is the same as the answer to the second, so the
        # stream stays in step.
        try:
            return self._exchange(request)
        except _NoAnswer as first:
            if self._sock is None:
                raise
            logger.info("%s: no answer (%s), sending again", self.host, first)
            self.resend_count += 1
            return self._exchange(request)

    def _discard_stale_bytes(self) -> None:
        # A late answer to an earlier, timed-out request would otherwise
        # be read as the answer to this one.
        assert self._sock is not None
        self._sock.setblocking(False)
        try:
            while True:
                chunk = self._sock.recv(4096)
                if not chunk:
                    raise _NoAnswer("connection closed by the box")
        except (BlockingIOError, InterruptedError):
            pass
        finally:
            self._sock.setblocking(True)

    def _receive(self, request: bytes) -> bytes:
        assert self._sock is not None
        want = modbus.expected_length(request)
        deadline = time.monotonic() + self.response_timeout_s
        answer = b""
        while len(answer) < want:
            left = deadline - time.monotonic()
            if left <= 0:
                break
            self._sock.settimeout(left)
            try:
                chunk = self._sock.recv(want - len(answer))
            except socket.timeout:
                break
            if not chunk:
                raise _NoAnswer("connection closed by the box")
            answer += chunk
            if (
                len(answer) >= 5
                and answer[1] == request[1] | modbus.exception_flag
            ):
                return answer[:5]
        if len(answer) < want:
            raise _NoAnswer(
                f"{len(answer)} of {want} bytes within "
                f"{self.response_timeout_s:.2f} s"
            )
        return answer

    def _keepalive_loop(self) -> None:
        period = max(self.keepalive_s / 4, 0.05)
        while not self._stop_keepalive.wait(period):
            if self._clock() - self._last_exchange < self.keepalive_s:
                continue
            try:
                self.read(modbus.read_input, probe_address, 1)
            except Exception as error:  # Keep the thread alive.
                logger.warning("%s: keep-alive failed: %s", self.host, error)


class _NoAnswer(Exception):
    """The box did not answer in time or closed the connection."""
