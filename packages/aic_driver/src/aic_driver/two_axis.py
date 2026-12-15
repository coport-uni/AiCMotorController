"""Two axes, each behind its own sLAN_all box, used as one machine."""

from __future__ import annotations

from aic_driver.axis import Axis, Profile, Status
from aic_driver.connection import Connection


class TwoAxis:
    """The OHT's X (travel) and Z (hoist) axes.

    Each axis has its own box and connection, so a drop-out on one box
    does not hold up the other.

    Args:
        x_host: IP address of the X axis box.
        z_host: IP address of the Z axis box.
        soft_limit: Allowed targets are ``-soft_limit..soft_limit``
            pulses around the zero of each driver.
        node: Modbus node of both drivers.
    """

    def __init__(
        self,
        x_host: str,
        z_host: str,
        soft_limit: int = 2000,
        node: int = 1,
    ) -> None:
        self.x = Axis(
            Connection(x_host, node), -soft_limit, soft_limit, name="x"
        )
        self.z = Axis(
            Connection(z_host, node), -soft_limit, soft_limit, name="z"
        )

    @property
    def axes(self) -> tuple[Axis, Axis]:
        return (self.x, self.z)

    def open(self) -> None:
        """Open both connections (each retries for up to 20 s)."""
        for axis in self.axes:
            axis.connection.open()

    def close(self) -> None:
        """Close both connections."""
        for axis in self.axes:
            axis.connection.close()

    def __enter__(self) -> TwoAxis:
        self.open()
        return self

    def __exit__(self, *exc_info: object) -> None:
        self.close()

    def status(self) -> tuple[Status, Status]:
        """Read both axes."""
        return self.x.status(), self.z.status()

    def move_to(
        self, x_target: int, z_target: int, profile: Profile = Profile()
    ) -> None:
        """Start both moves; both targets are checked before either.

        Raises:
            AxisError: If either target is outside its soft limit;
                nothing is sent to either axis then.
        """
        self.x.check_target(x_target)
        self.z.check_target(z_target)
        self.x.move_to(x_target, profile)
        self.z.move_to(z_target, profile)

    def stop(self, immediate: bool = False) -> None:
        """Stop both axes, Z first, even if one of them fails."""
        errors = []
        for axis in (self.z, self.x):
            try:
                axis.stop(immediate)
            except Exception as error:
                errors.append(error)
        if errors:
            raise errors[0]
