"""The aic_oht robot against two fake boxes."""

import time

import pytest
from aic_driver import modbus
from fake_aic import FakeAiC
from lerobot.robots.config import RobotConfig
from lerobot.robots.utils import make_robot_from_config

from lerobot_robot_aic_oht import AicOHT, AicOHTConfig, StartPoseError
from aic_driver import AxisError, HomeSettings
from lerobot_robot_aic_oht.config_aic_oht import (
    default_max_step_mm,
    default_pulses_per_mm,
    default_soft_limit_mm,
    default_x_max_mm,
    default_x_min_mm,
    default_z_max_mm,
    default_z_min_mm,
    x_home_settings,
    z_home_settings,
)

# Both fake boxes listen on the loopback address, each on its own port.
x_host = z_host = "127.0.0.1"


@pytest.fixture
def boxes():
    x_box, z_box = FakeAiC(), FakeAiC()
    yield x_box, z_box
    x_box.close()
    z_box.close()


def make_config(x_box, z_box, **options):
    # Most tests check the symmetric limits around the power-on zero;
    # the home search tests turn home_x or home_z on.
    options.setdefault("home_x", False)
    options.setdefault("home_z", False)
    return AicOHTConfig(
        x_ip=x_host,
        z_ip=z_host,
        x_port=x_box.port,
        z_port=z_box.port,
        watchdog_s=0,
        **options,
    )


def connected(config):
    oht = AicOHT(config)
    oht.connect()
    return oht


@pytest.fixture
def robot(boxes):
    oht = connected(make_config(*boxes))
    yield oht
    if oht.is_connected:
        oht.disconnect()


@pytest.fixture
def move_robot(boxes):
    # One absolute move or override per action (motion="move").
    oht = connected(make_config(*boxes, motion="move"))
    yield oht
    if oht.is_connected:
        oht.disconnect()


def start_coils(box):
    starts = (modbus.coil_abs_move, modbus.coil_position_override)
    return [
        w
        for w in box.writes
        if w[1] == modbus.write_coil and int.from_bytes(w[2:4], "big") in starts
    ]


def test_lerobot_builds_the_robot_from_its_type(boxes):
    assert RobotConfig.get_choice_class("aic_oht") is AicOHTConfig
    robot = make_robot_from_config(make_config(*boxes))
    assert isinstance(robot, AicOHT)
    assert not robot.is_connected


def test_observation_is_in_mm(boxes, robot):
    x_box, z_box = boxes
    x_box.position = round(10 * default_pulses_per_mm)
    z_box.position = round(-2.4 * default_pulses_per_mm)
    assert robot.get_observation() == {"x.pos": 10.0, "z.pos": -2.4}


def test_connect_and_observe_send_nothing(boxes, robot):
    for _ in range(5):
        robot.get_observation()
    assert boxes[0].writes == [] and boxes[1].writes == []


def test_action_moves_both_axes(boxes, move_robot):
    x_box, z_box = boxes
    sent = move_robot.send_action({"x.pos": 10.0, "z.pos": -5.0})
    assert sent == {"x.pos": 10.0, "z.pos": -5.0}
    assert x_box.target == 10 * default_pulses_per_mm
    assert z_box.target == -5 * default_pulses_per_mm


def test_step_is_clipped_against_the_last_command(boxes, robot):
    robot.send_action({"x.pos": 0.0, "z.pos": 0.0})
    far = 2.5 * default_max_step_mm
    sent = robot.send_action({"x.pos": far, "z.pos": -far})
    assert sent == {"x.pos": default_max_step_mm, "z.pos": -default_max_step_mm}


def test_target_is_clipped_to_the_soft_limit(boxes, move_robot):
    x_box, z_box = boxes
    move_robot.send_action({"x.pos": 0.0, "z.pos": 0.0})
    position = 0.0
    beyond = default_soft_limit_mm + default_max_step_mm
    while position < default_soft_limit_mm:
        sent = move_robot.send_action({"x.pos": beyond, "z.pos": 0.0})
        position = sent["x.pos"]
    assert position == default_soft_limit_mm
    assert x_box.target == default_soft_limit_mm * default_pulses_per_mm


def test_first_action_too_far_is_refused_and_nothing_sent(boxes, robot):
    too_far = default_max_step_mm + 1.0
    with pytest.raises(StartPoseError, match="nothing sent"):
        robot.send_action({"x.pos": too_far, "z.pos": 0.0})
    assert boxes[0].writes == [] and boxes[1].writes == []


def test_repeated_target_is_not_sent_again(boxes, move_robot):
    x_box, z_box = boxes
    move_robot.send_action({"x.pos": 2.0, "z.pos": 2.0})
    writes = (len(x_box.writes), len(z_box.writes))
    move_robot.send_action({"x.pos": 2.0, "z.pos": 2.0})
    assert (len(x_box.writes), len(z_box.writes)) == writes
    assert len(start_coils(x_box)) == 1


def test_non_finite_target_is_refused(boxes, robot):
    with pytest.raises(ValueError, match="non-finite"):
        robot.send_action({"x.pos": float("nan"), "z.pos": 0.0})
    assert boxes[0].writes == []


def test_disconnect_closes_both_boxes(boxes, robot):
    robot.send_action({"x.pos": 1.0, "z.pos": 1.0})
    robot.disconnect()
    assert not robot.is_connected


def test_disconnect_during_an_exception_stops_at_once(boxes, move_robot):
    x_box, z_box = boxes
    for box in boxes:
        box.hold_motion = True
    move_robot.send_action({"x.pos": 5.0, "z.pos": 5.0})
    assert x_box.moving and z_box.moving
    with pytest.raises(KeyboardInterrupt):
        try:
            raise KeyboardInterrupt
        finally:
            move_robot.disconnect()
    assert not x_box.moving and not z_box.moving
    assert move_robot.last_interrupt_stop_s is not None
    for box in boxes:
        assert box.writes[-1] == modbus.build_write_coil(
            1, modbus.coil_immediate_stop
        )


def test_tracking_action_moves_both_axes(boxes, robot):
    x_box, z_box = boxes
    robot.get_observation()
    robot.send_action({"x.pos": 5.0, "z.pos": -5.0})
    pulses = round(5.0 * default_pulses_per_mm)
    assert (x_box.target, z_box.target) == (pulses, -pulses)


def test_tracked_replay_ends_exactly_on_the_last_action(boxes, robot):
    # Like lerobot-replay: observe, then act, at 20 fps.
    x_box, z_box = boxes
    for box in boxes:
        box.timed_motion = True
    frames = 20
    for frame in range(frames + 1):
        robot.get_observation()
        mm = 5.0 * frame / frames
        robot.send_action({"x.pos": mm, "z.pos": -mm})
        time.sleep(0.05)
    robot.disconnect()
    last = round(5.0 * default_pulses_per_mm)
    assert (x_box.position, z_box.position) == (last, -last)
    assert x_box.ignored_starts == 0 and z_box.ignored_starts == 0


def test_interrupt_stops_moving_axes_at_once(boxes, robot):
    x_box, z_box = boxes
    for box in boxes:
        box.timed_motion = True
    robot.send_action({"x.pos": 0.0, "z.pos": 0.0})
    robot.send_action({"x.pos": 5.0, "z.pos": 5.0})
    for box in boxes:
        box.max_pps = 50  # Still moving when the interrupt comes.
    assert x_box.moving and z_box.moving
    with pytest.raises(KeyboardInterrupt):
        try:
            raise KeyboardInterrupt
        finally:
            robot.disconnect()
    assert not x_box.moving and not z_box.moving
    for box in boxes:
        assert box.writes[-1] == modbus.build_write_coil(
            1, modbus.coil_immediate_stop
        )


def test_disconnect_after_a_failure_does_not_wait_for_a_dead_box(boxes):
    # Bench 2026-12-16: after a cable pull the stop and the settle each
    # waited for the 20 s connect retry; the program hung until Ctrl-C.
    x_box, z_box = boxes
    robot = connected(make_config(*boxes))
    robot.send_action({"x.pos": 1.0, "z.pos": 1.0})
    x_box.unplugged = True
    started = time.monotonic()
    with pytest.raises(ConnectionError):
        try:
            raise ConnectionError("box lost")
        finally:
            robot.disconnect()
    assert time.monotonic() - started < 3.0
    assert z_box.writes[-1] == modbus.build_write_coil(
        1, modbus.coil_immediate_stop
    )


def homed_boxes(boxes):
    x_box, z_box = boxes
    z_box.position = -4000
    z_box.store_home_settings(z_home_settings)
    return x_box, z_box


def test_connect_homes_z_and_leaves_x_alone(boxes):
    x_box, z_box = homed_boxes(boxes)
    oht = connected(make_config(x_box, z_box, home_z=True))
    try:
        assert z_box.home_searches == 1
        assert x_box.writes == []
        z_mm = z_home_settings.position_set / default_pulses_per_mm
        assert oht.get_observation()["z.pos"] == pytest.approx(z_mm)
    finally:
        oht.disconnect()


def test_connect_refuses_other_home_settings_with_no_motion(boxes):
    x_box, z_box = boxes
    z_box.store_home_settings(
        HomeSettings(**{**z_home_settings.__dict__, "max_pps": 10000})
    )
    oht = AicOHT(make_config(x_box, z_box, home_z=True))
    with pytest.raises(AxisError, match="stored home settings"):
        oht.connect()
    assert not oht.is_connected
    assert z_box.home_searches == 0
    assert z_box.writes == x_box.writes == []


def test_homed_z_is_clipped_to_its_range(boxes):
    x_box, z_box = homed_boxes(boxes)
    oht = connected(
        make_config(x_box, z_box, home_z=True, motion="move", max_step_mm=500)
    )
    try:
        start = oht.get_observation()
        # The first action must stay within one step of the OHT.
        sent = oht.send_action({"x.pos": start["x.pos"], "z.pos": -10.0})
        assert sent["z.pos"] == pytest.approx(default_z_min_mm)
        sent = oht.send_action({"x.pos": 0.0, "z.pos": 1000.0})
        assert sent["z.pos"] == pytest.approx(default_z_max_mm)
        assert z_box.target == round(default_z_max_mm * default_pulses_per_mm)
    finally:
        oht.disconnect()


def test_connect_homes_x_then_z(boxes):
    x_box, z_box = homed_boxes(boxes)
    x_box.position = 5000
    x_box.store_home_settings(x_home_settings)
    oht = connected(make_config(x_box, z_box, home_x=True, home_z=True))
    try:
        assert x_box.home_searches == z_box.home_searches == 1
        park_mm = x_home_settings.position_set / default_pulses_per_mm
        observed = oht.get_observation()
        assert observed["x.pos"] == pytest.approx(park_mm)
        assert observed["z.pos"] == pytest.approx(park_mm)
    finally:
        oht.disconnect()


def test_wrong_x_home_settings_move_neither_axis(boxes):
    x_box, z_box = homed_boxes(boxes)
    x_box.store_home_settings(
        HomeSettings(**{**x_home_settings.__dict__, "offset": 0})
    )
    oht = AicOHT(make_config(x_box, z_box, home_x=True, home_z=True))
    with pytest.raises(AxisError, match="stored home settings"):
        oht.connect()
    assert not oht.is_connected
    assert x_box.home_searches == z_box.home_searches == 0
    assert x_box.writes == z_box.writes == []


def test_homed_x_is_clipped_to_its_range(boxes):
    x_box, z_box = boxes
    x_box.store_home_settings(x_home_settings)
    oht = connected(
        make_config(x_box, z_box, home_x=True, motion="move", max_step_mm=500)
    )
    try:
        start = oht.get_observation()
        sent = oht.send_action({"x.pos": -10.0, "z.pos": start["z.pos"]})
        assert sent["x.pos"] == pytest.approx(default_x_min_mm)
        sent = oht.send_action({"x.pos": 1000.0, "z.pos": 0.0})
        assert sent["x.pos"] == pytest.approx(default_x_max_mm)
        assert x_box.target == round(default_x_max_mm * default_pulses_per_mm)
    finally:
        oht.disconnect()


def test_home_x_range_must_be_ordered():
    with pytest.raises(ValueError, match="x_min_mm"):
        AicOHTConfig(x_ip="a", z_ip="b", x_min_mm=50.0, x_max_mm=40.0)


def test_home_z_range_must_be_ordered():
    with pytest.raises(ValueError, match="z_min_mm"):
        AicOHTConfig(x_ip="a", z_ip="b", z_min_mm=50.0, z_max_mm=40.0)
