"""
Classes or Structs:
    PlayerClassTemplate: Frozen description of a playable class such as Warrior or Rogue.

Purpose:
    This module describes what a character class starts with and how it grows.
    The class select screen, the player factory and level-ups all read the same template.
    Adding a class only needs a new entry in classes json.

Description:
    PlayerClassTemplate is a frozen slotted dataclass loaded from JSON by ContentLoader.
    It holds starting attributes, starting gear by slot, tunic colour and the level-up stat cycle.
    The level_stats tuple is walked in a loop, one stat per level gained.
"""

from __future__ import annotations

from dataclasses import dataclass

from aog.core.types import Color


@dataclass(frozen=True, slots=True)
class PlayerClassTemplate:
    key: str
    name: str
    blurb: str
    stats: dict[str, int]
    gear: dict[str, str]
    tunic: Color
    level_stats: tuple[str, ...]
