"""Configuration of the ``aic_oht_keyboard`` teleoperator."""

from dataclasses import dataclass

from aic_driver.connection import default_port
from lerobot.teleoperators.config import TeleoperatorConfig

# Step sizes selectable with "[" and "]". Held down, a key repeats about
# 30 times a second, so 0.2 mm gives about 6 mm/s (150 pps at 25 pulses
# per mm), within the 500 pps the driver allows.
step_choices_mm = (0.05, 0.1, 0.2, 0.5, 1.0, 2.0)
# Must match ``AicOHTConfig.pulses_per_mm``: one turn is 20 mm.
default_pulses_per_mm = 25.0


@TeleoperatorConfig.register_subclass("aic_oht_keyboard")
@dataclass(kw_only=True)
class AicOHTKeyboardConfig(TeleoperatorConfig):
    """Settings for the terminal keyboard teleoperator of the OHT.

    Attributes:
        x_ip: Address of the X (travel) axis box. Read once at connect,
            before the robot connects, to start from the measured
            position; each box takes one client at a time.
        z_ip: Address of the Z (hoist) axis box.
        x_port: TCP port of the X box.
        z_port: TCP port of the Z box.
        node: Modbus node of both drivers.
        pulses_per_mm: Must match the robot's ``pulses_per_mm``.
        step_mm: Initial step per key press, one of ``step_choices_mm``.
        home_at_start: If True, ``connect`` first moves every axis
            without a start point (``x_start_mm``, ``z_start_mm``) to
            encoder 0, the driver's zero, and its target starts at 0 mm.
            An axis with a start point is not moved here: the robot's
            home search parks it there. Off by default, so starting the
            program moves nothing.
        home_max_mm: Homing is refused, with no motion, when an axis is
            farther than this from 0, so an axis in an unexpected place
            is not dragged home unseen.
        home_timeout_s: Both axes must rest at 0 within this time, or
            they are stopped and ``connect`` fails.
        x_start_mm: If set, ``connect`` does not move X and X's target
            starts here, whatever X's encoder reads. For a robot that
            homes X on connect (``home_x``): the keyboard connects first,
            before X's zero moves to the -Limit sensor, so give the park
            point the robot's home search ends on (5 mm by default).
        z_start_mm: The same for Z and the robot's ``home_z``.
    """

    x_ip: str
    z_ip: str
    x_port: int = default_port
    z_port: int = default_port
    node: int = 1
    pulses_per_mm: float = default_pulses_per_mm
    step_mm: float = 0.2
    home_at_start: bool = False
    home_max_mm: float = 10.0
    home_timeout_s: float = 10.0
    x_start_mm: float | None = None
    z_start_mm: float | None = None

    def __post_init__(self) -> None:
        if self.step_mm not in step_choices_mm:
            raise ValueError(
                f"step_mm must be one of {step_choices_mm}, got {self.step_mm}"
            )
        if self.pulses_per_mm <= 0.0:
            raise ValueError("pulses_per_mm must be positive")
        if self.home_max_mm <= 0.0 or self.home_timeout_s <= 0.0:
            raise ValueError("home_max_mm and home_timeout_s must be positive")
