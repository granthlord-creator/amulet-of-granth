"""
Classes or Structs:
    ItemTemplate: Frozen description of one kind of gear, scroll or potion.

Purpose:
    This module describes every item kind the game knows about.
    Stat bonuses, weapon speed, elements and loot weights live together in one record.
    Enchanted copies share the same template and only differ in their item key.

Description:
    ItemTemplate is a frozen slotted dataclass loaded from items json.
    The consumable property marks scrolls and potions, and slots lists where gear may be worn.
    Two-handed weapons fit only the main hand, and launcher and ammo fields describe ranged gear.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from aog.content.constants import CONSUMABLE_KINDS, KIND_SLOTS
from aog.core.types import Color


@dataclass(frozen=True, slots=True)
class ItemTemplate:
    key: str
    name: str
    kind: str
    style: str
    color: Color
    attack: int = 0
    defense: int = 0
    max_hp: int = 0
    elemental: int = 0
    sand: int = 0
    attack_time: int = 100
    two_handed: bool = False
    stats: dict[str, int] = field(default_factory=dict)
    resists: dict[str, int] = field(default_factory=dict)
    min_floor: int = 1
    weight: int = 10
    unique: bool = False
    desc: str = ""
    element: str = ""
    lifesteal: int = 0
    stealth: int = 0
    thorns: int = 0
    regen: int = 0
    heavy: bool = False
    burden: int = 0
    shield: bool = False
    teaches: str = ""
    launcher: str = ""
    shots: int = 1
    reach: int = 0
    ranged_attack: int = 0
    velocity: int = 0
    pierce: bool = False
    armor_pierce: int = 0
    ammo_effect: str = ""
    effect_power: int = 0
    effect_turns: int = 0
    stack: int = 0
    recover: int = 0
    rare: bool = False
    base: str = ""
    tier: int = 0
    family: str = ""
    max_enchant: int = 0
    noise: int = 0
    block: int = 0
    crit: int = 0
    spell_power: int = 0
    fists: int = 0
    mana: int = 0
    harmful: bool = False
    familiar: bool = False
    rank: str = ""
    trait: str = ""
    mods: dict[str, int] = field(default_factory=dict)
    habit: dict[str, int] = field(default_factory=dict)
    honed: dict[str, int] = field(default_factory=dict)
    habit_text: str = ""
    honed_text: str = ""
    difficult: bool = False
    price: str = ""
    relic: str = ""

    @property
    def consumable(self) -> bool:
        return self.kind in CONSUMABLE_KINDS

    @property
    def is_launcher(self) -> bool:
        return self.kind == "weapon" and bool(self.launcher)

    @property
    def is_ammo(self) -> bool:
        return self.kind == "ammo"

    @property
    def slots(self) -> tuple[str, ...]:
        if self.consumable:
            return ()
        if self.two_handed:
            return ("hand1",)
        return KIND_SLOTS.get(self.kind, (self.kind,))
