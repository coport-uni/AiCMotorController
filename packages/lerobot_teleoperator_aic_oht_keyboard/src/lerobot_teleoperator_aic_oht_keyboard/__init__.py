"""LeRobot plugin: registers the ``aic_oht_keyboard`` teleoperator."""

from .aic_oht_keyboard import AicOHTKeyboard
from .config_aic_oht_keyboard import AicOHTKeyboardConfig

__all__ = ["AicOHTKeyboard", "AicOHTKeyboardConfig"]
