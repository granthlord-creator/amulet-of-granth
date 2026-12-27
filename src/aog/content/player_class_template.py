"""
Classes or Structs:
    PlayerClassTemplate: Frozen description of a playable class such as Warrior or Rogue.

Purpose:
    This module describes what a character class starts with.
    The character screen and the player factory read the same template.
    Adding a class only needs a new entry in classes json.

Description:
    PlayerClassTemplate is a frozen slotted dataclass loaded from JSON by CharacterContentLoader.
    It holds starting attributes, gear, bag items, abilities, spells and modifiers.
    How a hero grows is not listed, because the player chooses that on every level.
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
    abilities: tuple[str, ...] = ()
    mods: dict[str, int] = field(default_factory=dict)
    bag: tuple[str, ...] = ()
    pros: tuple[str, ...] = ()
    cons: tuple[str, ...] = ()
    spells: tuple[str, ...] = ()
    spare: dict[str, str] = field(default_factory=dict)
