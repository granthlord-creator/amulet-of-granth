"""
Classes or Structs:
    WeightedKey: Frozen monster or group key with a spawn weight.
    FloorSpec: Frozen description of which biome and monsters one floor uses.

Purpose:
    This module describes the monster mix of each floor.
    Early floors favour rats and goblins, while deeper floors bring skeletons and orcs.
    Special monsters such as the Deathadder and the Hunter pack are listed elsewhere.

Description:
    FloorSpec is a frozen slotted dataclass loaded from floors json.
    WeightedKey entries are drawn by weight, and spell_odds are percentages for each rarity.
    Keys may name a single monster or a group defined in the registry.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class WeightedKey:
    key: str
    weight: int


@dataclass(frozen=True, slots=True)
class FloorSpec:
    biome: str
    size: int
    monsters: tuple[WeightedKey, ...]
    gear_tiers: tuple[float, ...] = (100,)
    layout: str = ""
    boss: str = ""
    guards: tuple[str, ...] = ()
    spell_odds: tuple[float, ...] = ()
