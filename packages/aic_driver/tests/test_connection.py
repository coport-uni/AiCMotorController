"""Connection behaviour when the box drops out."""

import threading
import time

import pytest
from fake_aic import FakeAiC

from aic_driver import Axis, AxisError, Connection, ConnectionLost, modbus
from aic_driver.connection import quick_lock_wait_s

# Short timings keep the tests fast; the logic is the same as with the
# bench defaults.
fast = dict(
    connect_budget_s=3.0,
    connect_attempt_s=0.3,
    response_timeout_s=0.1,
    keepalive_s=0,
)


@pytest.fixture
def box():
    fake = FakeAiC()
    yield fake
    fake.close()


def connect(box, **overrides):
    options = {**fast, **overrides}
    connection = Connection("127.0.0.1", port=box.port, **options)
    connection.open()
    return connection


def test_open_retries_until_the_box_answers(box):
    # Like SLAN_2 after a long idle period: the first connections are
    # accepted but never answered.
    box.silent_connections = 2
    connection = connect(box)
    assert connection.is_open
    assert box.connections == 3
    connection.close()


def test_open_gives_up_after_the_budget(box):
    box.silent_connections = 1000
    started = time.monotonic()
    with pytest.raises(ConnectionLost):
        connect(box, connect_budget_s=0.8)
    assert time.monotonic() - started < 3.0


def test_read_reconnects_once_after_a_drop(box):
    connection = connect(box)
    axis = Axis(connection, -2000, 2000)
    box.close_after = 1
    status = axis.status()
    assert status.encoder == 0
    assert connection.reconnect_count == 1
    connection.close()


def test_lost_write_is_not_repeated(box):
    connection = connect(box)
    box.close_after = 1
    request = modbus.build_write_coil(1, modbus.coil_abs_move)
    with pytest.raises(ConnectionLost, match="not repeated"):
        connection.write(request)
    assert box.writes == []
    assert not connection.is_open
    connection.close()


def test_next_write_reconnects_after_a_lost_write(box):
    connection = connect(box)
    box.close_after = 1
    with pytest.raises(ConnectionLost):
        connection.write(modbus.build_write_coil(1, modbus.coil_abs_move))
    box.silent_connections = 1
    connection.write(modbus.build_write_coil(1, modbus.coil_slow_stop))
    assert box.writes == [modbus.build_write_coil(1, modbus.coil_slow_stop)]
    connection.close()


def test_stop_is_repeated_after_a_drop(box):
    connection = connect(box)
    axis = Axis(connection, -2000, 2000)
    box.close_after = 1
    axis.stop()
    assert box.writes == [modbus.build_write_coil(1, modbus.coil_slow_stop)]
    connection.close()


def test_keepalive_reads_while_idle(box):
    connection = connect(box, keepalive_s=0.2)
    reads_after_open = box.reads
    time.sleep(1.0)
    assert box.reads >= reads_after_open + 2
    connection.close()


def test_move_outside_soft_limit_sends_nothing(box):
    connection = connect(box)
    axis = Axis(connection, -2000, 2000)
    with pytest.raises(AxisError):
        axis.move_to(2001)
    assert box.writes == []
    connection.close()


def test_move_refused_while_in_emergency_stop(box):
    connection = connect(box)
    axis = Axis(connection, -2000, 2000)
    box.emergency = True
    with pytest.raises(AxisError, match="fault"):
        axis.move_to(100)
    assert box.writes == []
    connection.close()


def test_move_sends_profile_target_and_abs_coil(box):
    connection = connect(box)
    axis = Axis(connection, -2000, 2000)
    axis.move_to(-500)
    sent = [(w[1], int.from_bytes(w[2:4], "big")) for w in box.writes]
    assert sent == [
        (modbus.write_registers, 0x0002),
        (modbus.write_registers, 0x0008),
        (modbus.write_coil, modbus.coil_abs_move),
    ]
    assert axis.wait_settled(-500, timeout_s=1.0).encoder == -500
    connection.close()


def test_override_after_the_move_ended_restarts_with_abs_move(box):
    # Between prepare_move and start_move the move can end; the driver
    # then refuses the override (exception 4), so the abs coil is sent.
    connection = connect(box)
    axis = Axis(connection, -2000, 2000)
    box.hold_motion = True
    axis.move_to(500)
    coil = axis.prepare_move(800)
    assert coil == modbus.coil_position_override
    box.moving = False
    axis.start_move(coil)
    assert box.moving
    assert box.writes[-1] == modbus.build_write_coil(1, modbus.coil_abs_move)
    connection.close()


def test_start_is_retried_while_the_driver_finishes_a_move(box):
    connection = connect(box)
    axis = Axis(connection, -2000, 2000)
    box.hold_motion = True
    axis.move_to(500)
    coil = axis.prepare_move(800)
    box.moving = False
    box.busy_refusals = 3
    axis.start_move(coil)
    assert box.moving and box.busy_refusals == 0
    assert box.writes[-1] == modbus.build_write_coil(1, modbus.coil_abs_move)
    connection.close()


def test_quick_read_of_an_unplugged_box_fails_fast_without_reconnect(box):
    # A pulled cable: the box kept refusing new connections for 20 s+.
    connection = connect(box)
    box.unplugged = True
    started = time.monotonic()
    with pytest.raises(ConnectionLost, match="no answer"):
        connection.read(modbus.read_input, 0x03E7, 1, quick=True)
    assert time.monotonic() - started < 1.0
    assert box.connections == 1
    with pytest.raises(ConnectionLost, match="not connected"):
        connection.read(modbus.read_input, 0x03E7, 1, quick=True)
    assert box.connections == 1
    connection.close()


def test_quick_stop_waits_only_briefly_for_another_exchange(box):
    connection = connect(box)
    stop = modbus.build_write_coil(1, modbus.coil_immediate_stop)
    held = threading.Event()
    release = threading.Event()

    def hold_the_lock():
        with connection._lock:
            held.set()
            release.wait(5.0)

    holder = threading.Thread(target=hold_the_lock)
    holder.start()
    held.wait(1.0)
    started = time.monotonic()
    with pytest.raises(ConnectionLost, match="busy"):
        connection.write_repeatable(stop, quick=True)
    assert time.monotonic() - started < quick_lock_wait_s + 0.3
    release.set()
    holder.join()
    connection.write_repeatable(stop, quick=True)
    assert box.writes[-1] == stop
    connection.close()
