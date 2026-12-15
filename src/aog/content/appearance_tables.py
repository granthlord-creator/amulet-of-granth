"""
Classes or Structs:
    PotionLook: Frozen name and liquid colour of an unidentified potion.
    AppearanceTables: Frozen tables used to disguise scrolls and potions each run.

Purpose:
    This module holds the raw material for unidentified item names.
    Every run shuffles these looks so a Murky Potion means something new each time.
    Keeping them as data means more looks can be added without code changes.

Description:
    AppearanceTables is a frozen slotted dataclass loaded from appearances json.
    Scroll labels are built from the syllable list and seal colours mark each scroll kind.
    Potion looks pair a descriptive name with the liquid colour drawn on the icon.
"""

from __future__ import annotations

from dataclasses import dataclass

from aog.core.types import Color


@dataclass(frozen=True, slots=True)
class PotionLook:
    name: str
    color: Color


@dataclass(frozen=True, slots=True)
class AppearanceTables:
    scroll_syllables: tuple[str, ...]
    potion_looks: tuple[PotionLook, ...]
    seal_colors: tuple[Color, ...]
