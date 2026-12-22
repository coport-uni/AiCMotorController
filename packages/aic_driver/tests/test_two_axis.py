"""TwoAxis: starting both axes together, the watchdog, a busy box."""

import time

import pytest
from fake_aic import FakeAiC

from aic_driver import (
    AxisError,
    BoxBusy,
    Connection,
    ConnectionLost,
    HomeSettings,
    TwoAxis,
    modbus,
)
from aic_driver import axis as axis_module
from aic_driver import two_axis
from aic_driver.two_axis import status_reuse_s, watchdog_poll_s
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


def start_coils(box):
    starts = (modbus.coil_abs_move, modbus.coil_position_override)
    return [
        int.from_bytes(w[2:4], "big")
        for w in box.writes
        if w[1] == modbus.write_coil and int.from_bytes(w[2:4], "big") in starts
    ]


def test_move_uses_the_status_just_read(boxes):
    with make_oht(*boxes, watchdog_s=0) as oht:
        oht.status()
        reads = [box.reads for box in boxes]
        oht.move_to(300, -300)
        assert [box.reads for box in boxes] == reads
        # The status is used once: the next move reads again.
        oht.move_to(400, -400)
        assert [box.reads for box in boxes] == [r + 1 for r in reads]


def test_old_status_is_read_again(boxes):
    with make_oht(*boxes, watchdog_s=0) as oht:
        oht.status()
        time.sleep(2 * status_reuse_s)
        reads = [box.reads for box in boxes]
        oht.move_to(300, -300)
        assert [box.reads for box in boxes] == [r + 1 for r in reads]


def test_axis_with_an_unchanged_target_is_sent_nothing(boxes):
    x_box, z_box = boxes
    with make_oht(x_box, z_box, watchdog_s=0) as oht:
        oht.move_to(300, 100)
        x_writes = len(x_box.writes)
        oht.move_to(300, 200)
        assert len(x_box.writes) == x_writes
        assert z_box.target == 200 and z_box.position == 200


def test_stopped_axis_is_sent_its_target_again(boxes):
    x_box, z_box = boxes
    for box in boxes:
        box.hold_motion = True
    with make_oht(x_box, z_box, watchdog_s=0) as oht:
        oht.move_to(500, 500)
        oht.stop()
        oht.move_to(500, 500)
        for box in boxes:
            # Override refused at rest, then the absolute move.
            assert start_coils(box)[-1] == modbus.coil_abs_move
            assert box.moving
        oht.stop()


def test_old_rest_status_never_sends_abs_move_to_a_moving_axis(boxes):
    # A status read at rest, then the axis starts outside move_to: the
    # reused status is wrong. An absolute move would be ignored by a
    # moving driver, so the override must be sent.
    x_box, z_box = boxes
    x_box.hold_motion = True
    with make_oht(x_box, z_box, watchdog_s=0) as oht:
        oht.status()
        oht.x.move_to(500)
        assert x_box.moving
        oht.move_to(800, 0)
        assert start_coils(x_box)[-1] == modbus.coil_position_override
        assert x_box.target == 800
        oht.stop()


def coil_writes(box, coil):
    return [w for w in box.writes if w == modbus.build_write_coil(1, coil)]


@pytest.fixture
def timed_boxes(boxes):
    # Moves take time, at the speed in 0x0004, like the real driver.
    for box in boxes:
        box.timed_motion = True
    return boxes


def run_ramp(oht, boxes, end, frames=20, period=0.05):
    """Track 0 -> end over ``frames`` frames; return the largest gap."""
    largest_lead = 0
    for frame in range(frames + 1):
        target = round(end * frame / frames)
        oht.status()
        oht.track(target, -target)
        for box, sign in zip(boxes, (1, -1)):
            largest_lead = max(largest_lead, abs(box.target - sign * target))
        time.sleep(period)
    return largest_lead


def test_track_follows_a_ramp_and_ends_on_the_target(timed_boxes):
    x_box, z_box = timed_boxes
    with make_oht(x_box, z_box, watchdog_s=0) as oht:
        run_ramp(oht, timed_boxes, 400)
        x, z = oht.settle_at(400, -400, timeout_s=3.0)
    assert (x.commanded, z.commanded) == (400, -400)
    assert x_box.ignored_starts == 0 and z_box.ignored_starts == 0


def test_track_keeps_every_target_a_short_lead_ahead(timed_boxes):
    x_box, z_box = timed_boxes
    with make_oht(x_box, z_box, watchdog_s=0) as oht:
        largest_lead = run_ramp(oht, timed_boxes, 400)
        oht.settle_at(400, -400, timeout_s=3.0)
    assert largest_lead <= two_axis.track_lead_pulses


def test_track_sends_the_target_itself_once_it_stops(timed_boxes):
    x_box, z_box = timed_boxes
    with make_oht(x_box, z_box, watchdog_s=0) as oht:
        run_ramp(oht, timed_boxes, 400)
        oht.status()
        oht.track(400, -400)
        # The ramp down then ends on the target, not one lead beyond.
        assert (x_box.target, z_box.target) == (400, -400)
        oht.settle_at(400, -400, timeout_s=3.0)


def test_tracked_axis_stops_by_itself_when_calls_stop(timed_boxes):
    x_box, z_box = timed_boxes
    with make_oht(x_box, z_box, watchdog_s=0) as oht:
        run_ramp(oht, timed_boxes, 300, frames=10)
        time.sleep(1.5)
        x, z = oht.status()
        assert x.commanded_speed == 0 and z.commanded_speed == 0
        # It stopped where it was sent, not beyond.
        assert (x.commanded, z.commanded) == (x_box.target, z_box.target)


def test_watchdog_stops_a_tracked_move(timed_boxes):
    x_box, z_box = timed_boxes
    with make_oht(x_box, z_box, watchdog_s=watchdog_s) as oht:
        oht.track(0, 0)
        oht.track(100, -100)
        assert x_box.moving and z_box.moving
        for box in timed_boxes:
            box.max_pps = 50  # Still moving when the watchdog fires.
        time.sleep(watchdog_s + watchdog_slack_s + 0.1)
        assert oht.watchdog_trips == 1
    assert not x_box.moving and not z_box.moving


def test_steer_falls_back_to_abs_move_when_override_is_refused(timed_boxes):
    x_box, z_box = timed_boxes
    with make_oht(x_box, z_box, watchdog_s=0) as oht:
        now = oht.status()[0]
        oht.x.steer(200, 200, now)
        assert x_box.moving
        x_box.moving = False  # The move ended just before the override.
        oht.x.steer(300, 200, now)
        assert coil_writes(x_box, modbus.coil_abs_move)
        assert x_box.target == 300 and x_box.moving
        oht.stop()


def test_track_never_stops_a_move_to_change_its_speed(timed_boxes):
    # Issue #39: a decelerating stop and restart per speed change made Z
    # stand still for 0.3-0.5 s and then catch up, on every ramp.
    x_box, z_box = timed_boxes
    with make_oht(x_box, z_box, watchdog_s=0) as oht:
        oht.status()
        # A small first step, as a first key press, then a fast ramp.
        oht.track(5, -5)
        for frame in range(1, 15):
            oht.status()
            oht.track(5 + 20 * frame, -5 - 20 * frame)
            time.sleep(0.05)
        oht.settle_at(285, -285, timeout_s=3.0)
    for box in timed_boxes:
        assert coil_writes(box, modbus.coil_slow_stop) == []
        assert coil_writes(box, modbus.coil_immediate_stop) == []
        # Every move runs at the axis's top speed.
        assert box.max_pps == oht.x.max_speed_pps


def test_quick_stop_reaches_the_other_axis_and_fails_fast(boxes):
    x_box, z_box = boxes
    with make_oht(x_box, z_box, watchdog_s=0) as oht:
        x_box.unplugged = True
        started = time.monotonic()
        with pytest.raises(ConnectionLost):
            oht.stop(immediate=True, quick=True)
        assert time.monotonic() - started < 1.0
        assert stop_coils(z_box)


def test_watchdog_stops_the_other_axis_when_a_box_is_unplugged(boxes):
    # Bench 2026-12-16: the watchdog waited 20 s for the unplugged box
    # before it stopped anything.
    x_box, z_box = boxes
    for box in boxes:
        box.hold_motion = True
    with make_oht(x_box, z_box, watchdog_s=watchdog_s) as oht:
        oht.move_to(300, 300)
        x_box.unplugged = True
        deadline = time.monotonic() + 2.0
        while not stop_coils(z_box) and time.monotonic() < deadline:
            time.sleep(0.02)
        assert stop_coils(z_box)
        assert not z_box.moving


def register_writes(box):
    return [w for w in box.writes if w[1] == modbus.write_registers]


def test_steer_starts_a_move_with_one_register_write(timed_boxes):
    x_box, _ = timed_boxes
    with make_oht(x_box, timed_boxes[1], watchdog_s=0) as oht:
        now = oht.status()[0]
        oht.x.steer(200, 200, now)
        writes = register_writes(x_box)
        assert len(writes) == 1
        # Profile 0x0002-0x0007 and target 0x0008-0x0009 together.
        assert int.from_bytes(writes[0][2:4], "big") == 0x0002
        assert int.from_bytes(writes[0][4:6], "big") == 8
        assert x_box.target == 200 and x_box.max_pps == 200
        assert x_box.moving
        # Words 0x0006/0x0007: ramp up at steer_accel_pps2, down at
        # steer_decel_pps2 (issues #38, #39).
        accel_ms, decel_ms = modbus.words(writes[0][7:-2])[4:6]
        assert accel_ms == round(
            (200 - axis_module.steer_start_pps)
            * 1000
            / axis_module.steer_accel_pps2
        )
        assert decel_ms == round(200 * 1000 / axis_module.steer_decel_pps2)
        oht.stop()


def test_refused_start_is_retried_with_the_coil_only(timed_boxes):
    x_box, _ = timed_boxes
    with make_oht(x_box, timed_boxes[1], watchdog_s=0) as oht:
        now = oht.status()[0]
        x_box.busy_refusals = 1  # Still finishing the last move.
        oht.x.steer(200, 200, now)
        assert not x_box.moving
        oht.x.steer(200, 200, now)
        assert x_box.moving
        assert len(register_writes(x_box)) == 1
        assert len(coil_writes(x_box, modbus.coil_abs_move)) == 1
        oht.stop()


# Limit home search toward -Limit, ending parked at 125 (issue #37).
home_settings = HomeSettings(
    method=1,
    max_pps=250,
    start_pps=50,
    accel_ms=100,
    decel_ms=10,
    direction=1,
    offset=125,
    position_set=125,
)
home_timeout_s = 2.0


def home_coils(box):
    return [
        w
        for w in box.writes
        if w == modbus.build_write_coil(1, modbus.coil_home_search)
    ]


def test_home_ends_at_the_position_set_and_leaves_x_alone(boxes):
    x_box, z_box = boxes
    z_box.position = 3000
    z_box.store_home_settings(home_settings)
    with make_oht(x_box, z_box, watchdog_s=0) as oht:
        end = oht.home("z", home_settings, home_timeout_s)
    assert end.commanded == home_settings.position_set
    assert len(home_coils(z_box)) == 1
    assert x_box.writes == []


def test_home_refused_with_other_stored_settings(boxes):
    x_box, z_box = boxes
    # A driver still on the factory direction (CW) must not search.
    z_box.store_home_settings(
        HomeSettings(**{**home_settings.__dict__, "direction": 0})
    )
    with make_oht(x_box, z_box, watchdog_s=0) as oht:
        with pytest.raises(AxisError, match="stored home settings"):
            oht.home("z", home_settings, home_timeout_s)
    assert z_box.writes == []


def test_home_that_never_ends_is_stopped(boxes):
    x_box, z_box = boxes
    z_box.store_home_settings(home_settings)
    z_box.home_stalls = True
    with make_oht(x_box, z_box, watchdog_s=0) as oht:
        with pytest.raises(TimeoutError):
            oht.home("z", home_settings, 0.3)
    assert stop_coils(z_box)


def test_home_that_does_not_start_is_reported(boxes):
    x_box, z_box = boxes
    z_box.store_home_settings(home_settings)
    z_box.home_reads = 0
    with make_oht(x_box, z_box, watchdog_s=0) as oht:
        with pytest.raises(AxisError, match="did not start"):
            oht.home("z", home_settings, home_timeout_s)


def test_watchdog_never_stops_a_home_search(boxes):
    # A stop during a search ends it with a home search error that only
    # an alarm reset clears (bench, 2026-12-22).
    x_box, z_box = boxes
    z_box.store_home_settings(home_settings)
    # Every read takes longer than the watchdog time, and stays inside
    # the test answer timeout.
    short_watchdog_s = 0.05
    with make_oht(x_box, z_box, watchdog_s=short_watchdog_s) as oht:
        oht.track(0, 0)  # Arms the watchdog, as a caller before homing.
        z_box.answer_delay_s = short_watchdog_s + 0.02
        z_box.home_reads = 6
        oht.home("z", home_settings, 10.0)
        assert oht.watchdog_trips == 0
    assert stop_coils(z_box) == stop_coils(x_box) == []
    assert not z_box.home_error


def test_home_rides_out_refused_status_reads(boxes):
    # Bench 2026-12-22: one read during a search came back with exception
    # 4; the stop sent for it ended the search with a home search error.
    x_box, z_box = boxes
    z_box.store_home_settings(home_settings)
    z_box.home_reads = 6
    with make_oht(x_box, z_box, watchdog_s=0) as oht:
        z_box.writes.clear()
        original = z_box._answer
        refused = []

        def refuse_reads_mid_search(request):
            # Two reads refused once the search is under way.
            if z_box._homing_left == 3 and not refused:
                refused.append(True)
                z_box.refused_reads = 2
            return original(request)

        z_box._answer = refuse_reads_mid_search
        end = oht.home("z", home_settings, home_timeout_s)
    assert end.commanded == home_settings.position_set
    assert stop_coils(z_box) == []
    assert stop_coils(z_box, modbus.coil_slow_stop) == []
    assert not z_box.home_error


def test_home_refused_while_the_home_error_is_set(boxes):
    x_box, z_box = boxes
    z_box.store_home_settings(home_settings)
    z_box.home_error = True
    with make_oht(x_box, z_box, watchdog_s=0) as oht:
        with pytest.raises(AxisError, match="alarm reset"):
            oht.home("z", home_settings, home_timeout_s)
    assert z_box.writes == []


def test_home_that_ends_with_an_error_is_reported(boxes):
    x_box, z_box = boxes
    z_box.store_home_settings(home_settings)
    z_box.home_reads = 30
    with make_oht(x_box, z_box, watchdog_s=0) as oht:
        oht.z.connection.write(
            modbus.build_write_coil(1, modbus.coil_home_search)
        )
        oht.z.status()
        # Someone else stops the search, like the watchdog did.
        oht.z.stop(immediate=True)
        assert z_box.home_error
        with pytest.raises(AxisError, match="alarm reset"):
            oht.home("z", home_settings, home_timeout_s)


def test_axis_range_replaces_the_symmetric_limit(boxes):
    with make_oht(*boxes, watchdog_s=0, z_range=(125, 11125)) as oht:
        with pytest.raises(AxisError, match="outside"):
            oht.move_to(0, 100)
        with pytest.raises(AxisError, match="outside"):
            oht.move_to(0, 11126)
        oht.move_to(-2000, 11125)
