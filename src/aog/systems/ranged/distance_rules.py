"""
Classes or Structs:
    DistanceRules: Makes a Ranger's shots stronger from afar and weaker up close.

Purpose:
    This module holds the heart of the Ranger, whose weapon is distance.
    Every tile past the third adds damage, up to a limit.
    A shot at an enemy next to the shooter loses much of its power.

Description:
    DistanceRules is stateless and reads two class traits, so other heroes are not changed.
    The distance is measured from where the missile was shot, not from where the hero is now.
    The note method gives the aiming hint the same numbers as the hit.
"""

from __future__ import annotations

from aog.content import modifier_keys as mk
from aog.core.types import Point
from aog.systems.ranged.constants import LONG_FROM, LONG_STEPS
from aog.systems.traits.modifiers import Modifiers


class DistanceRules:
    @staticmethod
    def pct(mods: Modifiers, start: Point, tile: Point) -> int:
        """Percent of the normal damage that a shot over this distance deals."""
        distance = max(abs(tile[0] - start[0]), abs(tile[1] - start[1]))
        if distance <= 1:
            return 100 - mods.get(mk.CLOSE_SHOT)
        return 100 + mods.get(mk.LONG_SHOT) * min(LONG_STEPS, max(0, distance - LONG_FROM))

    @staticmethod
    def most(mods: Modifiers) -> int:
        """The most that distance can give to a shot."""
        return 100 + mods.get(mk.LONG_SHOT) * LONG_STEPS

    @classmethod
    def note(cls, mods: Modifiers, start: Point, tile: Point) -> str:
        change = cls.pct(mods, start, tile) - 100
        if not change:
            return ""
        return f"Long shot: +{change}%" if change > 0 else f"Too close: {change}%"
