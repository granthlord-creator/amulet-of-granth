"""
Classes or Structs:
    GearTrait: Frozen special effect of an Awakened weapon, shield or piece of armour.
    GearRankCatalog: Frozen odds, stats and traits of ranked gear.

Purpose:
    This module holds everything that can make a plain sword or helmet special.
    Each trait belongs to certain slots, so players learn where to look for it.
    Balance changes happen in gear_ranks json and never in code.

Description:
    Both classes are frozen slotted dataclasses filled once by GearRankLoader.
    Groups are short words such as melee or heavy_armor that an item belongs to.
    Nothing here rolls dice, so any thread may read it.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, field

from aog.content.item_template import ItemTemplate

WEAPON, ARMOUR = "weapon", "armour"


@dataclass(frozen=True, slots=True)
class GearTrait:
    key: str
    name: str
    on: tuple[str, ...] = ()
    mods: Mapping[str, int] = field(default_factory=dict)
    text: str = ""
    element: str = ""
    light: bool = False
    habit: Mapping[str, int] = field(default_factory=dict)
    changes: Mapping[str, int] = field(default_factory=dict)
    difficult: bool = False
    price: str = ""
    bases: tuple[str, ...] = ()
    not_on: tuple[str, ...] = ()
    likes: tuple[str, ...] = ()


@dataclass(frozen=True, slots=True)
class GearRankCatalog:
    rank_odds: Mapping[str, Mapping[str, Mapping[str, float]]]
    champion_magic: int
    legendary_stats: Mapping[str, tuple[str, ...]]
    traits: Mapping[str, GearTrait]
    stat_weights: Mapping[str, Mapping[str, int]] = field(default_factory=dict)

    @staticmethod
    def side(item: ItemTemplate) -> str:
        magic = GearRankCatalog.is_magic(item)
        return WEAPON if item.kind == "weapon" or magic else ARMOUR

    @staticmethod
    def is_magic(item: ItemTemplate) -> bool:
        """Staves, wands and orbs, which live from their spell power."""
        return item.kind in ("weapon", "offhand") and item.spell_power > 0

    @staticmethod
    def groups(item: ItemTemplate) -> frozenset[str]:
        """The words under which traits look for this item."""
        if item.is_launcher:
            return frozenset({"launcher", "bow"} if item.launcher == "bow" else {"launcher"})
        if GearRankCatalog.is_magic(item):
            return frozenset({"magic"})
        if item.kind == "weapon":
            return frozenset({"melee", item.style})
        if item.shield:
            return frozenset({"shield"})
        heavy = {"heavy_armor"} if item.kind == "armor" and item.heavy else set()
        return frozenset({item.kind, *heavy})

    def stats_of(self, item: ItemTemplate) -> dict[str, int]:
        """Every random stat the item can have, with its weight; fitting ones weigh more."""
        likes = self.stat_weights.get(item.base, {})
        return {stat: likes.get(stat, 1) for stat in self.legendary_stats[self.side(item)]}

    def traits_of(self, item: ItemTemplate) -> tuple[GearTrait, ...]:
        groups = self.groups(item)
        return tuple(
            trait
            for trait in self.traits.values()
            if item.base not in trait.not_on
            and (groups & set(trait.on) or item.base in trait.bases)
        )
