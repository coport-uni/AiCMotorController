"""Modbus RTU frames for the AiC-D driver.

Builds requests and checks answers. Only the function codes, coils and
holding registers that bench tests exercised (2026-12-15; the home
search coil on 2026-12-22) are allowed; everything else raises
``ValueError`` before a byte is sent.
"""

from __future__ import annotations

read_coils = 0x01
read_holding = 0x03
read_input = 0x04
write_coil = 0x05
write_registers = 0x10

coil_emergency_stop = 0x000B
coil_alarm_reset = 0x000C
coil_abs_move = 0x0011
coil_rel_move = 0x0012
coil_home_search = 0x0015
coil_immediate_stop = 0x0016
coil_slow_stop = 0x0017
coil_position_override = 0x001C

allowed_coils = frozenset(
    {
        coil_emergency_stop,
        coil_alarm_reset,
        coil_abs_move,
        coil_rel_move,
        coil_home_search,
        coil_immediate_stop,
        coil_slow_stop,
        coil_position_override,
    }
)
# Speed profile 0x0002-0x0007 and target 0x0008-0x0009 only. Stored
# settings (0x1388 and up) and the factory-reset registers are never
# written by this driver.
allowed_holding_writes = range(0x0002, 0x000A)

coil_on = 0xFF00
exception_flag = 0x80


# Exception code the AiC-D returns for an override coil at rest (bench,
# 2026-12-15); Modbus calls it "slave device failure".
exception_device_failure = 4


class ModbusError(Exception):
    """An answer that is malformed, has a bad CRC or is an exception.

    Attributes:
        code: The Modbus exception code, or None if the answer was not a
            Modbus exception.
    """

    def __init__(self, message: str, code: int | None = None) -> None:
        super().__init__(message)
        self.code = code


def crc16(data: bytes) -> bytes:
    """Return the Modbus RTU CRC of ``data``, low byte first."""
    crc = 0xFFFF
    for byte in data:
        crc ^= byte
        for _ in range(8):
            if crc & 1:
                crc = (crc >> 1) ^ 0xA001
            else:
                crc >>= 1
    return crc.to_bytes(2, "little")


def _frame(body: bytes) -> bytes:
    return body + crc16(body)


def build_read(node: int, function: int, address: int, count: int) -> bytes:
    """Build a read request for FC01, FC03 or FC04.

    Raises:
        ValueError: For any other function code or a bad count.
    """
    if function not in (read_coils, read_holding, read_input):
        raise ValueError(f"function 0x{function:02X} is not a read")
    if not 1 <= count <= 125:
        raise ValueError(f"count {count} out of range")
    body = bytes([node, function]) + address.to_bytes(2, "big")
    return _frame(body + count.to_bytes(2, "big"))


def build_write_coil(node: int, address: int) -> bytes:
    """Build an FC05 request that turns command coil ``address`` on.

    Raises:
        ValueError: If the coil is not on the allow list.
    """
    if address not in allowed_coils:
        raise ValueError(f"coil 0x{address:04X} is not allowed")
    body = bytes([node, write_coil]) + address.to_bytes(2, "big")
    return _frame(body + coil_on.to_bytes(2, "big"))


def build_write_registers(node: int, address: int, values: list[int]) -> bytes:
    """Build an FC16 request writing 16-bit ``values`` from ``address``.

    Raises:
        ValueError: If any register is outside the allow list.
    """
    last = address + len(values) - 1
    if (
        not values
        or address not in allowed_holding_writes
        or last not in allowed_holding_writes
    ):
        raise ValueError(f"holding 0x{address:04X}-0x{last:04X} not allowed")
    data = b"".join((v & 0xFFFF).to_bytes(2, "big") for v in values)
    body = (
        bytes([node, write_registers])
        + address.to_bytes(2, "big")
        + len(values).to_bytes(2, "big")
        + bytes([len(data)])
    )
    return _frame(body + data)


def expected_length(request: bytes) -> int:
    """Return the length of a normal answer to ``request``."""
    function = request[1]
    if function in (write_coil, write_registers):
        return 8
    count = int.from_bytes(request[4:6], "big")
    if function == read_coils:
        return 5 + (count + 7) // 8
    return 5 + 2 * count


def check_answer(request: bytes, answer: bytes) -> bytes:
    """Validate ``answer`` to ``request`` and return its data bytes.

    For reads the data bytes are the payload; for writes they are the
    echoed address and value.

    Raises:
        ModbusError: On a short answer, bad CRC, wrong node or function,
            an exception answer, or a write echo that does not match.
    """
    if len(answer) < 5:
        raise ModbusError(f"short answer {answer.hex(' ') or '-'}")
    if crc16(answer[:-2]) != answer[-2:]:
        raise ModbusError(f"bad CRC in {answer.hex(' ')}")
    if answer[0] != request[0]:
        raise ModbusError(f"answer from node {answer[0]}")
    if answer[1] == request[1] | exception_flag:
        raise ModbusError(f"exception code {answer[2]}", code=answer[2])
    if answer[1] != request[1]:
        raise ModbusError(f"answer function 0x{answer[1]:02X}")
    if len(answer) != expected_length(request):
        raise ModbusError(f"answer length {len(answer)}")
    if request[1] in (write_coil, write_registers):
        if answer[:6] != request[:6]:
            raise ModbusError("write echo does not match the request")
        return answer[2:6]
    return answer[3:-2]


def words(payload: bytes) -> list[int]:
    """Split a register payload into unsigned 16-bit words."""
    return [
        int.from_bytes(payload[i : i + 2], "big")
        for i in range(0, len(payload), 2)
    ]


def int32(high: int, low: int) -> int:
    """Join two words, high first, into a signed 32-bit value."""
    value = (high << 16) | low
    return value - (1 << 32) if value & 0x80000000 else value


def split32(value: int) -> list[int]:
    """Split a signed 32-bit value into two words, high first."""
    value &= 0xFFFFFFFF
    return [value >> 16, value & 0xFFFF]
