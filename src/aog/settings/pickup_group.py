"""
Classes or Structs:
    PickupGroup: The kinds of items the player can pick up by walking over them.

Purpose:
    This module sorts all items into a few groups for the auto-pickup switches.
    Players think in potions and arrows, not in helmet and belt slots.
    Everything that can be worn shares one group.

Description:
    PickupGroup is an Enum whose value is stored in the settings file.
    The of method finds the group for an item kind, and gear is the fallback.
    The label property is the text on the settings screen.
"""

from __future__ import annotations

from enum import Enum


class PickupGroup(Enum):
    POTIONS = "potion"
    SCROLLS = "scroll"
    TOMES = "tome"
    AMMO = "ammo"
    GEAR = "gear"

    @classmethod
    def of(cls, kind: str) -> PickupGroup:
        return next((group for group in cls if group.value == kind), cls.GEAR)

    @property
    def label(self) -> str:
        return {"ammo": "Arrows and bolts", "gear": "Weapons and gear"}.get(
            self.value, f"{self.value.title()}s"
        )
