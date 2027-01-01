"""
Classes or Structs:
    PriceList: What tiers, ranks and single items are worth in gold.
    GoldBudget: How much gold lies on a floor and how much a thief takes.
    ShopKind: One kind of shop with its name and its shelves.
    ShopBook: Everything about gold and shops in one place.

Purpose:
    This module describes the economy of a run as plain data.
    All numbers stay together, so a playtest can change them without touching any rule.
    The planner, the stocker and the appraiser read the same book.

Description:
    The four classes are frozen dataclasses that ShopContentLoader fills from shops.json.
    Shelves name a sort of goods and how many pieces of it a shop has.
    Suits lists the weapon bases and armour families that fit each class.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, field

from aog.core.types import Color

TIME_SAND = "time_sand"


@dataclass(frozen=True, slots=True)
class PriceList:
    tiers: tuple[int, ...]
    ranks: Mapping[str, int]
    small_kinds: frozenset[str]
    small_pct: int
    enchantment: int
    ammo: int
    tomes: tuple[int, ...]
    unique: int
    time_sand: int
    items: Mapping[str, int]


@dataclass(frozen=True, slots=True)
class GoldBudget:
    base: int
    per_floor: int
    swing_pct: int
    piles: tuple[int, ...]
    stolen_part: int
    least_stolen: int


@dataclass(frozen=True, slots=True)
class ShopKind:
    key: str
    name: str
    short: str
    weight: int
    color: Color
    greeting: str
    shelves: Mapping[str, int]


@dataclass(frozen=True, slots=True)
class ShopBook:
    values: PriceList
    gold: GoldBudget
    first_floor: int
    counts: Mapping[str, tuple[int, ...]]
    better_tier_pct: int
    cheap: int
    ranks: Mapping[str, Mapping[str, int]]
    kinds: Mapping[str, ShopKind]
    suits: Mapping[str, Mapping[str, tuple[str, ...]]] = field(default_factory=dict)
