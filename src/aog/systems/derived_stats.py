"""
Classes or Structs:
    DerivedStats: Frozen set of every number the player's race, class, gear and buffs produce.

Purpose:
    This module bundles the player's final combat numbers in one immutable record.
    Combat, the HUD and the character sheet all need the same totals.
    Computing them once per question avoids scattered and inconsistent formulas.

Description:
    DerivedStats is a frozen slotted dataclass produced by StatsSystem.
    The attribute method maps the short stat keys to the matching field.
    Procs lists on-hit elements, and mods keeps the summed race, class and perk modifiers.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, field
from types import MappingProxyType

from aog.systems.traits.modifiers import Modifiers


@dataclass(frozen=True, slots=True)
class DerivedStats:
    strength: int
    vitality: int
    dexterity: int
    intelligence: int
    speed: int
    max_hp: int
    weapon: int
    attack_time: int
    phys_min: int
    phys_max: int
    elemental: int
    defense: int
    crit: int
    dodge: int
    max_sand: int
    procs: tuple[str, ...]
    lifesteal: int
    thorns: int
    regen_every: int
    crit_mult: int = 200
    block: int = 0
    damage_pct: int = 0
    martial: bool = False
    finesse: bool = False
    stealth: int = 0
    spell_power: int = 0
    mana: int = 0
    mods: Modifiers = Modifiers()
    resists: Mapping[str, int] = field(default_factory=lambda: MappingProxyType({}))

    def attribute(self, key: str) -> int:
        return {
            "str": self.strength,
            "vit": self.vitality,
            "dex": self.dexterity,
            "int": self.intelligence,
            "spd": self.speed,
        }[key]
