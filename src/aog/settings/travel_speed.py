"""
Classes or Structs:
    TravelSpeed: How fast the hero takes automatic steps.

Purpose:
    This module lets every player choose the pace of automatic travel.
    Some players want to see each step, and others only want to arrive.
    The same name always means the same pace, for exploring and for walking.

Description:
    TravelSpeed is an Enum whose value is stored in the settings file.
    The pause property is the wait between two steps in seconds.
    INSTANT has no wait at all, so AutoPilot fills each frame with steps.
"""

from __future__ import annotations

from enum import Enum

PAUSES = {"slow": 0.15, "normal": 0.075, "fast": 0.02, "instant": 0.0}


class TravelSpeed(Enum):
    SLOW = "slow"
    NORMAL = "normal"
    FAST = "fast"
    INSTANT = "instant"

    @property
    def pause(self) -> float:
        return PAUSES[self.value]
