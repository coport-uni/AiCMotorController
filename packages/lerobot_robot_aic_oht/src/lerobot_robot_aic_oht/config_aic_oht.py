"""Configuration of the ``aic_oht`` LeRobot robot."""

from dataclasses import dataclass

from aic_driver.connection import default_port
from aic_driver.two_axis import default_watchdog_s
from lerobot.robots.config import RobotConfig

# The LSM4-NK235630-1620 stage has a 20 mm lead: one motor turn (500
# pulses) moves the carriage 20 mm (issue #35).
default_pulses_per_mm = 25.0
# +-1000 pulses at 25 pulses per mm, inside the driver's +-2000.
default_soft_limit_mm = 40.0
# Stage 4 sends a +10 mm target in one action, so one step may be 10 mm.
default_max_step_mm = 10.0
# How actions reach the drivers; see ``AicOHTConfig.motion``.
motion_modes = ("track", "move")


@RobotConfig.register_subclass("aic_oht")
@dataclass(kw_only=True)
class AicOHTConfig(RobotConfig):
    """Settings for the two-axis OHT (overhead hoist transport).

    Attributes:
        x_ip: Address of the X (travel) axis box. Required.
        z_ip: Address of the Z (hoist) axis box. Required.
        x_port: TCP port of the X box.
        z_port: TCP port of the Z box.
        node: Modbus node of both AiC-D drivers.
        pulses_per_mm: Encoder pulses per mm of travel, both axes.
        soft_limit_mm: Targets are kept within ``-soft_limit_mm`` to
            ``+soft_limit_mm`` of each driver's zero.
        max_step_mm: Largest change of a target per action, against the
            previous command. The first action is refused, not clipped,
            if it is further than this from the measured position.
        watchdog_s: Quiet time after which ``aic_driver`` stops both
            axes; 0 turns the watchdog off.
        disconnect_settle_s: How long ``disconnect`` waits for the last
            target to be reached before it stops both axes.
        motion: ``"track"`` runs the axes continuously and sets their
            speed every action (``TwoAxis.track``), for actions that
            change every frame. ``"move"`` sends one absolute move or
            override per action (``TwoAxis.move_to``); the driver then
            stops and starts between small steps (issue #31).
    """

    x_ip: str
    z_ip: str
    x_port: int = default_port
    z_port: int = default_port
    node: int = 1
    pulses_per_mm: float = default_pulses_per_mm
    soft_limit_mm: float = default_soft_limit_mm
    max_step_mm: float = default_max_step_mm
    watchdog_s: float = default_watchdog_s
    disconnect_settle_s: float = 10.0
    motion: str = "track"

    def __post_init__(self) -> None:
        super().__post_init__()
        for name in (
            "pulses_per_mm",
            "soft_limit_mm",
            "max_step_mm",
            "disconnect_settle_s",
        ):
            if getattr(self, name) <= 0.0:
                raise ValueError(f"{name} must be positive")
        if self.watchdog_s < 0.0:
            raise ValueError("watchdog_s must not be negative")
        if self.motion not in motion_modes:
            raise ValueError(f"motion must be one of {motion_modes}")
