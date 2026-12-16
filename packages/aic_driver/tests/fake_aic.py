"""A fake sLAN_all box with an AiC-D behind it, for tests.

It answers the frames the driver sends, moves its position instantly to
each accepted target, and can misbehave the way SLAN_2 does: stay
silent on the first connections, or close a connection after a number
of requests.
"""

from __future__ import annotations

import socket
import threading
import time

from aic_driver import modbus


class FakeAiC:
    """A TCP server on 127.0.0.1 that plays one AiC-D driver.

    Attributes:
        silent_connections: The next this many connections are accepted
            but never answered, like SLAN_2 after a long idle period.
        close_after: If set, close the current connection after this
            many more requests (the request that hits zero gets no
            answer).
        position: Commanded and encoder position, pulses.
        target: Holding 0x0008-0x0009 as last written.
        writes: Every write request received, in order.
        reads: Number of read requests answered.
        servo_on: Output bit 4.
        emergency: State bit 13.
        hold_motion: If True, a start coil leaves the axis moving (speed
            reported, position unchanged) until a stop coil, instead of
            jumping to the target.
        moving: True while a held motion runs.
        answer_delay_s: Pause before every answer, like the 61 ms of
            the real box.
        write_times: ``time.monotonic()`` of every write, in order.
        busy_refusals: Refuse this many more start coils (exception 4),
            like a driver that is finishing a move.
    """

    def __init__(self) -> None:
        self.hold_motion = False
        self.busy_refusals = 0
        self.moving = False
        self.answer_delay_s = 0.0
        self.write_times: list[float] = []
        self.silent_connections = 0
        self.close_after: int | None = None
        self.position = 0
        self.target = 0
        self.writes: list[bytes] = []
        self.reads = 0
        self.connections = 0
        self.servo_on = True
        self.emergency = False
        self._server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self._server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self._server.bind(("127.0.0.1", 0))
        self._server.listen(4)
        self.port = self._server.getsockname()[1]
        self._running = True
        self._thread = threading.Thread(target=self._serve, daemon=True)
        self._thread.start()

    def close(self) -> None:
        self._running = False
        self._server.close()

    def _serve(self) -> None:
        while self._running:
            try:
                client, _ = self._server.accept()
            except OSError:
                return
            self.connections += 1
            silent = self.silent_connections > 0
            if silent:
                self.silent_connections -= 1
            threading.Thread(
                target=self._handle, args=(client, silent), daemon=True
            ).start()

    def _handle(self, client: socket.socket, silent: bool) -> None:
        with client:
            while self._running:
                try:
                    head = client.recv(2)
                except OSError:
                    return
                if len(head) < 2:
                    return
                rest_len = 6 if head[1] != modbus.write_registers else 5
                rest = self._recv_exact(client, rest_len)
                request = head + rest
                if head[1] == modbus.write_registers:
                    request += self._recv_exact(client, request[6] + 2)
                if silent:
                    continue
                if self.close_after is not None:
                    self.close_after -= 1
                    if self.close_after <= 0:
                        self.close_after = None
                        return
                answer = self._answer(request)
                if self.answer_delay_s:
                    time.sleep(self.answer_delay_s)
                client.sendall(answer)

    @staticmethod
    def _recv_exact(client: socket.socket, n: int) -> bytes:
        data = b""
        while len(data) < n:
            chunk = client.recv(n - len(data))
            if not chunk:
                break
            data += chunk
        return data

    def _answer(self, request: bytes) -> bytes:
        node, function = request[0], request[1]
        address = int.from_bytes(request[2:4], "big")
        if function == modbus.read_input:
            self.reads += 1
            count = int.from_bytes(request[4:6], "big")
            block = self._monitor()
            data = block[address - 0x03E7 :][:count]
            data += [0] * (count - len(data))
            payload = b"".join(v.to_bytes(2, "big") for v in data)
            body = bytes([node, function, len(payload)]) + payload
            return body + modbus.crc16(body)
        refuse = (
            function == modbus.write_coil
            and address == modbus.coil_position_override
            and not self.moving
        )
        if (
            function == modbus.write_coil
            and address in (modbus.coil_abs_move, modbus.coil_position_override)
            and self.busy_refusals > 0
        ):
            # Like a driver finishing a move: start coils are refused.
            self.busy_refusals -= 1
            refuse = True
        if refuse:
            # The real AiC-D refuses an override at rest (exception 4).
            body = bytes([node, function | modbus.exception_flag, 4])
            return body + modbus.crc16(body)
        self.writes.append(request)
        self.write_times.append(time.monotonic())
        if function == modbus.write_registers and address == 0x0008:
            w = modbus.words(request[7:-2])
            self.target = modbus.int32(w[0], w[1])
        if function == modbus.write_coil:
            if address in (modbus.coil_abs_move, modbus.coil_position_override):
                if self.hold_motion:
                    self.moving = True
                else:
                    self.position = self.target
            if address in (modbus.coil_slow_stop, modbus.coil_immediate_stop):
                self.moving = False
            if address == modbus.coil_emergency_stop:
                self.emergency = True
            if address == modbus.coil_alarm_reset:
                self.emergency = False
        return request[:6] + modbus.crc16(request[:6])

    def _monitor(self) -> list[int]:
        pos = modbus.split32(self.position)
        speed = modbus.split32(250 if self.moving else 0)
        in_position = 0 if self.moving else 1
        outputs = (in_position << 1) | (int(self.servo_on) << 4)
        state = (1 << 13) if self.emergency else 0
        return [
            0, *pos, *pos, *speed, *speed,
            0, 0, state, 0, 0, 0, outputs,
        ]  # fmt: skip
