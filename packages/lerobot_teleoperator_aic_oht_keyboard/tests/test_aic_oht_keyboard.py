"""The aic_oht_keyboard teleoperator against two fake boxes."""

import pytest
from fake_aic import FakeAiC
from lerobot.teleoperators.config import TeleoperatorConfig
from lerobot.teleoperators.utils import make_teleoperator_from_config

from lerobot_teleoperator_aic_oht_keyboard import (
    AicOHTKeyboard,
    AicOHTKeyboardConfig,
)
from lerobot_teleoperator_aic_oht_keyboard.config_aic_oht_keyboard import (
    default_pulses_per_mm,
    step_choices_mm,
)

host = "127.0.0.1"


@pytest.fixture
def boxes():
    x_box, z_box = FakeAiC(), FakeAiC()
    yield x_box, z_box
    x_box.close()
    z_box.close()


def make_config(x_box, z_box, **options):
    return AicOHTKeyboardConfig(
        x_ip=host, z_ip=host, x_port=x_box.port, z_port=z_box.port, **options
    )


@pytest.fixture
def keyboard(boxes):
    teleop = AicOHTKeyboard(make_config(*boxes))
    teleop.connect()
    yield teleop
    if teleop.is_connected:
        teleop.disconnect()


def test_lerobot_builds_the_teleoperator_from_its_type(boxes):
    assert (
        TeleoperatorConfig.get_choice_class("aic_oht_keyboard")
        is AicOHTKeyboardConfig
    )
    teleop = make_teleoperator_from_config(make_config(*boxes))
    assert isinstance(teleop, AicOHTKeyboard)


def test_first_action_is_the_measured_position(boxes):
    x_box, z_box = boxes
    x_box.position = round(3.0 * default_pulses_per_mm)
    z_box.position = round(-1.6 * default_pulses_per_mm)
    teleop = AicOHTKeyboard(make_config(*boxes))
    teleop.connect()
    assert teleop.get_action() == {"x.pos": 3.0, "z.pos": -1.6}
    teleop.disconnect()


def test_connect_reads_and_releases_both_boxes(boxes, keyboard):
    # The robot connects next; a box takes one client at a time.
    for box in boxes:
        assert box.reads > 0 and box.writes == []
    other = AicOHTKeyboard(make_config(*boxes))
    other.connect()
    other.disconnect()


def test_keys_move_one_axis_by_one_step(keyboard):
    step = keyboard.step_mm
    keyboard.feed("ddd")
    action = keyboard.get_action()
    assert action["x.pos"] == pytest.approx(3 * step)
    keyboard.feed("aw")
    action = keyboard.get_action()
    assert action == {
        "x.pos": pytest.approx(2 * step),
        "z.pos": pytest.approx(step),
    }


def test_brackets_change_the_step_within_the_choices(keyboard):
    keyboard.feed("]" * 20)
    keyboard.get_action()
    assert keyboard.step_mm == step_choices_mm[-1]
    keyboard.feed("[" * 20)
    keyboard.get_action()
    assert keyboard.step_mm == step_choices_mm[0]


def test_other_keys_are_ignored(keyboard):
    before = keyboard.get_action()
    keyboard.feed("xyz 123\n")
    assert keyboard.get_action() == before


def test_unknown_step_is_refused(boxes):
    with pytest.raises(ValueError, match="step_mm"):
        make_config(*boxes, step_mm=0.3)


def test_home_at_start_moves_both_axes_to_zero(boxes):
    x_box, z_box = boxes
    for box in boxes:
        box.timed_motion = True
    x_box.position = round(3.0 * default_pulses_per_mm)
    z_box.position = round(-2.0 * default_pulses_per_mm)
    teleop = AicOHTKeyboard(make_config(*boxes, home_at_start=True))
    teleop.connect()
    assert (x_box.position, z_box.position) == (0, 0)
    assert teleop.get_action() == {"x.pos": 0.0, "z.pos": 0.0}
    teleop.disconnect()


def test_homing_beyond_the_limit_is_refused_without_motion(boxes):
    x_box, z_box = boxes
    x_box.position = round(12.0 * default_pulses_per_mm)
    teleop = AicOHTKeyboard(
        make_config(*boxes, home_at_start=True, home_max_mm=10.0)
    )
    with pytest.raises(ValueError, match="not homing, x at 12.00 mm"):
        teleop.connect()
    assert not teleop.is_connected
    for box in boxes:
        assert box.writes == []


def test_z_start_leaves_z_to_the_robot(boxes):
    # Issue #42: a robot with home_z homes Z after the keyboard connects,
    # so the keyboard must not take Z's position in the old frame.
    x_box, z_box = boxes
    x_box.position = round(3.0 * default_pulses_per_mm)
    z_box.position = round(300.0 * default_pulses_per_mm)
    teleop = AicOHTKeyboard(make_config(*boxes, z_start_mm=5.0))
    teleop.connect()
    assert teleop.get_action() == {"x.pos": 3.0, "z.pos": 5.0}
    for box in boxes:
        assert box.writes == []
    teleop.disconnect()


def test_home_at_start_with_z_start_homes_x_only(boxes):
    x_box, z_box = boxes
    for box in boxes:
        box.timed_motion = True
    x_box.position = round(3.0 * default_pulses_per_mm)
    # Far beyond home_max_mm: Z is not homed, so this is no reason to
    # refuse.
    z_far = round(300.0 * default_pulses_per_mm)
    z_box.position = z_far
    teleop = AicOHTKeyboard(
        make_config(*boxes, home_at_start=True, z_start_mm=5.0)
    )
    teleop.connect()
    assert (x_box.position, z_box.position) == (0, z_far)
    assert teleop.get_action() == {"x.pos": 0.0, "z.pos": 5.0}
    teleop.disconnect()


def test_home_at_start_with_x_start_homes_z_only(boxes):
    x_box, z_box = boxes
    for box in boxes:
        box.timed_motion = True
    x_far = round(300.0 * default_pulses_per_mm)
    x_box.position = x_far
    z_box.position = round(-2.0 * default_pulses_per_mm)
    teleop = AicOHTKeyboard(
        make_config(*boxes, home_at_start=True, x_start_mm=5.0)
    )
    teleop.connect()
    assert (x_box.position, z_box.position) == (x_far, 0)
    assert teleop.get_action() == {"x.pos": 5.0, "z.pos": 0.0}
    teleop.disconnect()


def test_both_start_points_leave_both_axes_to_the_robot(boxes):
    # Issue #44: with home_x and home_z the robot parks both axes, so
    # home_at_start has nothing to move and the boxes are not touched.
    x_box, z_box = boxes
    x_box.position = round(300.0 * default_pulses_per_mm)
    z_box.position = round(-300.0 * default_pulses_per_mm)
    teleop = AicOHTKeyboard(
        make_config(*boxes, home_at_start=True, x_start_mm=5.0, z_start_mm=5.0)
    )
    teleop.connect()
    assert teleop.get_action() == {"x.pos": 5.0, "z.pos": 5.0}
    for box in boxes:
        assert box.writes == []
    teleop.disconnect()


def test_without_home_at_start_nothing_moves(boxes):
    x_box, _ = boxes
    x_box.position = round(3.0 * default_pulses_per_mm)
    teleop = AicOHTKeyboard(make_config(*boxes))
    teleop.connect()
    assert x_box.position == round(3.0 * default_pulses_per_mm)
    for box in boxes:
        assert box.writes == []
    teleop.disconnect()
