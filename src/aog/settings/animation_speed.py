"""
Classes or Structs:
    AnimationSpeed: How fast movement is shown on the screen.

Purpose:
    This module lets patient and impatient players both enjoy the game.
    Only the picture gets faster, because the rules count turns and not seconds.
    Three clear choices are easier to pick from than a number.

Description:
    AnimationSpeed is an Enum whose value is stored in the settings file.
    The rate property multiplies the time that moving pictures receive.
    INSTANT uses a rate so high that every movement ends within one frame.
"""

from __future__ import annotations

from enum import Enum

RATES = {"normal": 1.0, "fast": 2.0, "instant": 1000.0}


class AnimationSpeed(Enum):
    NORMAL = "normal"
    FAST = "fast"
    INSTANT = "instant"

    @property
    def rate(self) -> float:
        return RATES[self.value]

    def pause(self, seconds: float) -> float:
        """How long to wait between two automatic steps."""
        return 0.0 if self is AnimationSpeed.INSTANT else seconds / self.rate
