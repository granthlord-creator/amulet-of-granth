"""
Classes or Structs:
    TrinketKind: Frozen facts about rings, amulets, capes or belts, such as their possible stats.
    TrinketMaterial: Frozen gem or hide with the element it protects from.
    TrinketTrait: Frozen special effect of an Awakened item.
    AwakenedRolls: Frozen count of random stats beside a trait, and the odds of a resistance.
    LegendaryRolls: Frozen sizes and counts of a legendary item's random stats.
    TrinketCatalog: Frozen tables from which every ring, amulet, cape and belt is rolled.

Purpose:
    This module holds everything that decides what small gear can be.
    These items have no fixed list, so the tables take the place of one.
    Balance changes happen in trinkets json and never in code.

Description:
    All classes are frozen slotted dataclasses filled once by TrinketLoader.
    Sizes are listed by material tier, from tier 1 to tier 6.
    Nothing here rolls dice, so any thread may read it.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, field

from aog.core.types import Color

Span = tuple[int, int]


@dataclass(frozen=True, slots=True)
class TrinketKind:
    kind: str
    name: str
    style: str
    weight: int
    stats: Mapping[str, int]


@dataclass(frozen=True, slots=True)
class TrinketMaterial:
    key: str
    name: str
    kinds: tuple[str, ...]
    element: str
    color: Color


@dataclass(frozen=True, slots=True)
class TrinketTrait:
    key: str
    name: str
    kind: str
    mods: Mapping[str, int]
    text: str
    difficult: bool = False
    price: str = ""


@dataclass(frozen=True, slots=True)
class AwakenedRolls:
    rolls: int
    resistance_pct: int


@dataclass(frozen=True, slots=True)
class LegendaryRolls:
    attribute: tuple[Span, ...]
    resistance: tuple[Span, ...]
    rolls: tuple[int, ...]
    resistance_share: float
    flawed_pct: int = 0


@dataclass(frozen=True, slots=True)
class TrinketCatalog:
    kinds: Mapping[str, TrinketKind]
    traits: Mapping[str, TrinketTrait]
    materials: Mapping[str, TrinketMaterial]
    material_resistance: tuple[int, ...]
    rank_odds: Mapping[str, Mapping[str, int]]
    champion_odds: Mapping[str, int]
    attribute: tuple[Span, ...]
    extras: Mapping[str, tuple[int, ...]]
    resistance: tuple[int, ...]
    awakened: AwakenedRolls
    legendary: LegendaryRolls
    favoured: Mapping[str, Mapping[str, int]] = field(default_factory=dict)
    opposed_pct: int = 0

    def traits_of(self, kind: str) -> tuple[TrinketTrait, ...]:
        return tuple(trait for trait in self.traits.values() if trait.kind == kind)

    def materials_of(self, kind: str) -> tuple[TrinketMaterial, ...]:
        return tuple(m for m in self.materials.values() if kind in m.kinds)
