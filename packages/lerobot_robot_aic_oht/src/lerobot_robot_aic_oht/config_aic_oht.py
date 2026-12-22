"""Configuration of the ``aic_oht`` LeRobot robot."""

from dataclasses import dataclass

from aic_driver.axis import HomeSettings
from aic_driver.connection import default_port
from aic_driver.two_axis import default_watchdog_s
from lerobot.robots.config import RobotConfig

# The LSM4-NK235630-1620 stage has a 20 mm lead: one motor turn (500
# pulses) moves the carriage 20 mm (issue #35).
default_pulses_per_mm = 25.0
# +-1000 pulses at 25 pulses per mm, inside the driver's +-2000.
default_soft_limit_mm = 40.0
# Z homed at its -Limit sensor (issue #37): 0 is the sensor edge and
# +Limit turns on about 458 mm from it (bench, 2026-12-21). The search
# parks Z 5 mm off the sensor; the top keeps about 13 mm from +Limit.
default_z_min_mm = 5.0
default_z_max_mm = 445.0
# X homed the same way (issue #44): +Limit stops X 11494 pulses
# (459.8 mm) from the -Limit edge (bench, 2026-12-22), so X keeps the
# same 5 mm park point and about 15 mm from +Limit.
default_x_min_mm = 5.0
default_x_max_mm = 445.0
# Up to 458 mm at 10 mm/s, plus finding the edge again.
default_home_timeout_s = 60.0
# The limit home search as set up on motor 2 (2026-12-22): toward
# -Limit (CCW) at 250 pps (10 mm/s) with a 10 ms stop, then 125 pulses
# (5 mm) on, where the position reads 125, so 0 stays the sensor edge.
z_home_settings = HomeSettings(
    method=1,
    max_pps=250,
    start_pps=50,
    accel_ms=100,
    decel_ms=10,
    direction=1,
    offset=125,
    position_set=125,
)
# Motor 1 holds the same settings (written 2026-12-22, issue #44).
x_home_settings = z_home_settings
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
        soft_limit_mm: Targets of an axis that is not homed (``home_x``
            or ``home_z`` off) are kept within ``-soft_limit_mm`` to
            ``+soft_limit_mm`` of the driver's zero.
        home_x: If True, ``connect`` runs the limit home search on X,
            so that X's 0 is the -Limit sensor edge whatever the
            position at power on, and X targets are kept within
            ``x_min_mm`` to ``x_max_mm``. The driver must hold
            ``x_home_settings``, or ``connect`` fails with no motion.
        x_min_mm: Lowest X target when ``home_x`` is on.
        x_max_mm: Highest X target when ``home_x`` is on.
        home_z: If True, ``connect`` runs the limit home search on Z,
            so that Z's 0 is the -Limit sensor edge whatever the
            position at power on, and Z targets are kept within
            ``z_min_mm`` to ``z_max_mm``. The driver must hold
            ``z_home_settings``, or ``connect`` fails with no motion.
        z_min_mm: Lowest Z target when ``home_z`` is on.
        z_max_mm: Highest Z target when ``home_z`` is on.
        home_timeout_s: How long each home search may take.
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
    home_x: bool = True
    x_min_mm: float = default_x_min_mm
    x_max_mm: float = default_x_max_mm
    home_z: bool = True
    z_min_mm: float = default_z_min_mm
    z_max_mm: float = default_z_max_mm
    home_timeout_s: float = default_home_timeout_s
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
            "home_timeout_s",
        ):
            if getattr(self, name) <= 0.0:
                raise ValueError(f"{name} must be positive")
        if not 0.0 <= self.x_min_mm < self.x_max_mm:
            raise ValueError("need 0 <= x_min_mm < x_max_mm")
        if not 0.0 <= self.z_min_mm < self.z_max_mm:
            raise ValueError("need 0 <= z_min_mm < z_max_mm")
        if self.watchdog_s < 0.0:
            raise ValueError("watchdog_s must not be negative")
        if self.motion not in motion_modes:
            raise ValueError(f"motion must be one of {motion_modes}")
