"""The aic_oht robot against two fake boxes."""

import pytest
from aic_driver import modbus
from fake_aic import FakeAiC
from lerobot.robots.config import RobotConfig
from lerobot.robots.utils import make_robot_from_config

from lerobot_robot_aic_oht import AicOHT, AicOHTConfig, StartPoseError
from lerobot_robot_aic_oht.config_aic_oht import (
    default_max_step_mm,
    default_pulses_per_mm,
    default_soft_limit_mm,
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
    return AicOHTConfig(
        x_ip=x_host,
        z_ip=z_host,
        x_port=x_box.port,
        z_port=z_box.port,
        watchdog_s=0,
        **options,
    )


@pytest.fixture
def robot(boxes):
    oht = AicOHT(make_config(*boxes))
    oht.connect()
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
    z_box.position = round(-2.5 * default_pulses_per_mm)
    assert robot.get_observation() == {"x.pos": 10.0, "z.pos": -2.5}


def test_connect_and_observe_send_nothing(boxes, robot):
    for _ in range(5):
        robot.get_observation()
    assert boxes[0].writes == [] and boxes[1].writes == []


def test_action_moves_both_axes(boxes, robot):
    x_box, z_box = boxes
    sent = robot.send_action({"x.pos": 10.0, "z.pos": -5.0})
    assert sent == {"x.pos": 10.0, "z.pos": -5.0}
    assert x_box.target == 10 * default_pulses_per_mm
    assert z_box.target == -5 * default_pulses_per_mm


def test_step_is_clipped_against_the_last_command(boxes, robot):
    robot.send_action({"x.pos": 0.0, "z.pos": 0.0})
    far = 2.5 * default_max_step_mm
    sent = robot.send_action({"x.pos": far, "z.pos": -far})
    assert sent == {"x.pos": default_max_step_mm, "z.pos": -default_max_step_mm}


def test_target_is_clipped_to_the_soft_limit(boxes, robot):
    x_box, z_box = boxes
    robot.send_action({"x.pos": 0.0, "z.pos": 0.0})
    position = 0.0
    beyond = default_soft_limit_mm + default_max_step_mm
    while position < default_soft_limit_mm:
        sent = robot.send_action({"x.pos": beyond, "z.pos": 0.0})
        position = sent["x.pos"]
    assert position == default_soft_limit_mm
    assert x_box.target == default_soft_limit_mm * default_pulses_per_mm


def test_first_action_too_far_is_refused_and_nothing_sent(boxes, robot):
    too_far = default_max_step_mm + 1.0
    with pytest.raises(StartPoseError, match="nothing sent"):
        robot.send_action({"x.pos": too_far, "z.pos": 0.0})
    assert boxes[0].writes == [] and boxes[1].writes == []


def test_repeated_target_is_not_sent_again(boxes, robot):
    x_box, z_box = boxes
    robot.send_action({"x.pos": 2.0, "z.pos": 2.0})
    writes = (len(x_box.writes), len(z_box.writes))
    robot.send_action({"x.pos": 2.0, "z.pos": 2.0})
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


def test_disconnect_during_an_exception_stops_at_once(boxes, robot):
    x_box, z_box = boxes
    for box in boxes:
        box.hold_motion = True
    robot.send_action({"x.pos": 5.0, "z.pos": 5.0})
    assert x_box.moving and z_box.moving
    with pytest.raises(KeyboardInterrupt):
        try:
            raise KeyboardInterrupt
        finally:
            robot.disconnect()
    assert not x_box.moving and not z_box.moving
    assert robot.last_interrupt_stop_s is not None
    for box in boxes:
        assert box.writes[-1] == modbus.build_write_coil(
            1, modbus.coil_immediate_stop
        )
