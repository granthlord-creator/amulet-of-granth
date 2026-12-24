"""
Classes or Structs:
    WeightedKey: Frozen monster or group key with a spawn weight.
    RareSpawn: Frozen monster or group key with a chance to appear once on a floor.
    FloorSpec: Frozen description of which biome and monsters one floor uses.

Purpose:
    This module describes the monster mix of each of the ten floors.
    Early floors favour rats and goblins, while deeper floors bring cultists and skeletons.
    Rare spawns such as the Deathadder and the Hunter pack are rolled separately.

Description:
    FloorSpec is a frozen slotted dataclass loaded from floors json.
    WeightedKey entries are drawn with weighted random choice, and RareSpawn entries roll their
    chance.
    Keys may name a single monster or a group defined in the registry.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class WeightedKey:
    key: str
    weight: int


@dataclass(frozen=True, slots=True)
class RareSpawn:
    key: str
    chance: float


@dataclass(frozen=True, slots=True)
class FloorSpec:
    biome: str
    size: int
    monsters: tuple[WeightedKey, ...]
    rare: tuple[RareSpawn, ...] = ()
