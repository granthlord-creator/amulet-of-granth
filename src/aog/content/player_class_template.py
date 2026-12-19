"""
Classes or Structs:
    PlayerClassTemplate: Frozen description of a playable class such as Warrior or Rogue.

Purpose:
    This module describes what a character class starts with and how it grows.
    The character screen, the player factory and level-ups all read the same template.
    Adding a class only needs a new entry in classes json.

Description:
    PlayerClassTemplate is a frozen slotted dataclass loaded from JSON by CharacterContentLoader.
    It holds starting attributes, gear, bag items, abilities, spells, modifiers and the stat cycle.
    The level_stats tuple is walked in a loop, one stat per level gained.
"""

from __future__ import annotations

from dataclasses import dataclass, field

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
    abilities: tuple[str, ...] = ()
    mods: dict[str, int] = field(default_factory=dict)
    bag: tuple[str, ...] = ()
    pros: tuple[str, ...] = ()
    cons: tuple[str, ...] = ()
    spells: tuple[str, ...] = ()
