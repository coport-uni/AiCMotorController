"""TwoAxis: starting both axes together, the watchdog, a busy box."""

import time

import pytest
from fake_aic import FakeAiC

from aic_driver import AxisError, BoxBusy, Connection, TwoAxis, modbus
from aic_driver.two_axis import watchdog_poll_s
from test_connection import fast

# The real box answers in about 61 ms; the fake waits as long so that
# a sequential start would show up as a large gap.
box_answer_s = 0.06
start_gap_limit_s = 0.05
watchdog_s = 0.25
# The watchdog thread looks every 20 ms and the stop takes one exchange.
watchdog_slack_s = 0.15


@pytest.fixture
def boxes():
    x_box, z_box = FakeAiC(), FakeAiC()
    yield x_box, z_box
    x_box.close()
    z_box.close()


def make_oht(x_box, z_box, **options):
    ports = {"x": x_box.port, "z": z_box.port}

    def factory(host, node):
        return Connection("127.0.0.1", node, port=ports[host], **fast)

    return TwoAxis("x", "z", connection_factory=factory, **options)


def start_coil_time(box):
    for request, when in zip(box.writes, box.write_times):
        if request[1] == modbus.write_coil and int.from_bytes(
            request[2:4], "big"
        ) in (modbus.coil_abs_move, modbus.coil_position_override):
            return when
    raise AssertionError("no start coil was sent")


def stop_coils(box, coil=modbus.coil_immediate_stop):
    # The watchdog uses the immediate stop.
    return [w for w in box.writes if w == modbus.build_write_coil(1, coil)]


def test_both_axes_start_together(boxes):
    x_box, z_box = boxes
    for box in boxes:
        box.answer_delay_s = box_answer_s
    with make_oht(x_box, z_box, watchdog_s=0) as oht:
        oht.move_to(300, -300)
        gap = abs(start_coil_time(x_box) - start_coil_time(z_box))
        assert gap < start_gap_limit_s
        x, z = oht.wait_settled(300, -300, timeout_s=2.0)
    assert (x.encoder, z.encoder) == (300, -300)


def test_targets_checked_before_anything_is_sent(boxes):
    x_box, z_box = boxes
    with make_oht(x_box, z_box, watchdog_s=0) as oht:
        with pytest.raises(AxisError):
            oht.move_to(100, 2001)
    assert x_box.writes == [] and z_box.writes == []


def test_fault_on_one_axis_starts_neither(boxes):
    x_box, z_box = boxes
    z_box.emergency = True
    with make_oht(x_box, z_box, watchdog_s=0) as oht:
        with pytest.raises(AxisError, match="fault"):
            oht.move_to(100, 100)
    starts = (modbus.coil_abs_move, modbus.coil_position_override)
    for box in boxes:
        assert not any(
            w[1] == modbus.write_coil
            and int.from_bytes(w[2:4], "big") in starts
            for w in box.writes
        )


def test_watchdog_stops_both_when_the_caller_goes_quiet(boxes):
    x_box, z_box = boxes
    for box in boxes:
        box.hold_motion = True
    with make_oht(x_box, z_box, watchdog_s=watchdog_s) as oht:
        oht.move_to(500, 500)
        started = time.monotonic()
        while x_box.moving or z_box.moving:
            assert time.monotonic() - started < 2.0
            time.sleep(0.01)
        quiet = time.monotonic() - started
        assert oht.watchdog_trips == 1
    assert watchdog_s <= quiet + watchdog_poll_s < watchdog_s + watchdog_slack_s
    assert len(stop_coils(x_box)) == 1 and len(stop_coils(z_box)) == 1


def test_keep_moving_holds_the_watchdog_off(boxes):
    x_box, z_box = boxes
    for box in boxes:
        box.hold_motion = True
    with make_oht(x_box, z_box, watchdog_s=watchdog_s) as oht:
        oht.move_to(500, 500)
        until = time.monotonic() + 4 * watchdog_s
        while time.monotonic() < until:
            oht.keep_moving()
            time.sleep(watchdog_s / 5)
        assert oht.watchdog_trips == 0
        assert x_box.moving and z_box.moving
        oht.stop()


def test_waiting_for_settle_holds_the_watchdog_off(boxes):
    x_box, z_box = boxes
    for box in boxes:
        box.answer_delay_s = box_answer_s
    with make_oht(x_box, z_box, watchdog_s=watchdog_s) as oht:
        oht.move_to(200, 200)
        oht.wait_settled(200, 200, timeout_s=2.0)
        time.sleep(2 * watchdog_s)
        assert oht.watchdog_trips == 0
    for box in boxes:
        for coil in (modbus.coil_immediate_stop, modbus.coil_slow_stop):
            assert stop_coils(box, coil) == []


def test_refused_connection_names_the_busy_box():
    # A port that was just freed refuses connections, like a box that
    # already serves another program.
    fake = FakeAiC()
    port = fake.port
    fake.close()
    # Windows answers a closed local port only after about 2 s of SYN
    # retries, so one attempt must be allowed to last that long.
    options = {**fast, "connect_budget_s": 0.5, "connect_attempt_s": 5.0}
    connection = Connection("127.0.0.1", port=port, **options)
    with pytest.raises(BoxBusy, match="another program"):
        connection.open()


def test_watchdog_leaves_axes_at_rest_alone(boxes):
    # The fake reaches each target at once, like a move that has ended
    # before the caller goes quiet.
    x_box, z_box = boxes
    with make_oht(x_box, z_box, watchdog_s=watchdog_s) as oht:
        oht.move_to(100, 100)
        time.sleep(4 * watchdog_s)
        assert oht.watchdog_trips == 0
    for box in boxes:
        for coil in (modbus.coil_immediate_stop, modbus.coil_slow_stop):
            assert stop_coils(box, coil) == []


def test_status_reads_both_boxes_at_once(boxes):
    for box in boxes:
        box.answer_delay_s = box_answer_s
    with make_oht(*boxes, watchdog_s=0) as oht:
        started = time.monotonic()
        oht.status()
        took = time.monotonic() - started
    # One after the other would take two answer delays.
    assert took < 1.5 * box_answer_s
