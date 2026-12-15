"""Frame building and answer checking."""

import pytest

from aic_driver import modbus

# Frames captured on the bench on 2026-12-15 (claude_test logs).
bench_read_monitor = bytes.fromhex("01 04 03 e7 00 10 41 b5")
bench_relative_move = bytes.fromhex("01 05 00 12 ff 00 2c 3f")
bench_target_minus_ten = bytes.fromhex("01 10 00 08 00 02 04 ff ff ff f6 33 9b")


def test_build_read_matches_bench_frame():
    assert modbus.build_read(1, modbus.read_input, 0x03E7, 16) == (
        bench_read_monitor
    )


def test_build_write_coil_matches_bench_frame():
    assert modbus.build_write_coil(1, modbus.coil_rel_move) == (
        bench_relative_move
    )


def test_negative_target_is_signed_32_bit_high_word_first():
    frame = modbus.build_write_registers(1, 0x0008, modbus.split32(-10))
    assert frame == bench_target_minus_ten


@pytest.mark.parametrize("value", [0, 1, -1, 2000, -2000, 2**31 - 1, -(2**31)])
def test_split_and_join_32_bit(value):
    assert modbus.int32(*modbus.split32(value)) == value


def test_coil_outside_allow_list_is_refused():
    memory_initialize = 0x14BB
    with pytest.raises(ValueError):
        modbus.build_write_coil(1, memory_initialize)


@pytest.mark.parametrize("address", [0x0001, 0x0009, 0x1388, 0x14BA])
def test_holding_write_outside_allow_list_is_refused(address):
    with pytest.raises(ValueError):
        modbus.build_write_registers(1, address, [0, 0])


def test_write_function_is_not_a_read():
    with pytest.raises(ValueError):
        modbus.build_read(1, modbus.write_coil, 0, 1)


def test_check_answer_returns_payload():
    request = modbus.build_read(1, modbus.read_input, 0x0064, 2)
    body = bytes([1, 4, 4, 0x12, 0x34, 0x56, 0x78])
    answer = body + modbus.crc16(body)
    assert modbus.check_answer(request, answer) == bytes.fromhex("12345678")


def test_check_answer_rejects_bad_crc():
    request = modbus.build_read(1, modbus.read_input, 0x0064, 1)
    body = bytes([1, 4, 2, 0, 1])
    answer = body + b"\x00\x00"
    with pytest.raises(modbus.ModbusError, match="CRC"):
        modbus.check_answer(request, answer)


def test_check_answer_rejects_exception():
    request = modbus.build_read(1, modbus.read_holding, 0x0002, 1)
    body = bytes([1, 0x83, 2])
    with pytest.raises(modbus.ModbusError, match="exception code 2"):
        modbus.check_answer(request, body + modbus.crc16(body))


def test_check_answer_rejects_wrong_write_echo():
    request = modbus.build_write_coil(1, modbus.coil_slow_stop)
    other = modbus.build_write_coil(1, modbus.coil_immediate_stop)
    with pytest.raises(modbus.ModbusError, match="echo"):
        modbus.check_answer(request, other)
