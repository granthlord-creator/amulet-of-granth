"""
Classes or Structs:
    SpecialSpawn: Frozen description of one special monster or pack and where it is common.
    SpecialTable: Frozen list of all specials with the numbers that decide how many appear.

Purpose:
    This module describes the special monsters that can turn up on many different floors.
    Players should never know which floor holds the Hunter or a Deathadder.
    Depth only shifts the odds, apart from a first floor that keeps deadly specials off new heroes.

Description:
    SpecialTable is a frozen slotted dataclass loaded from floors json.
    A floor makes a few draws, and each draw names one spawn or nothing at all.
    A spawn that is still barred keeps its share of the draws, so it never makes others common.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class SpecialSpawn:
    key: str
    weight: float
    common_floor: int
    first_floor: int = 1
    deep_key: str = ""
    branch: str = "dungeon"

    def weight_on(self, floor: int, fade: float) -> float:
        """Full weight from the common floor on, and less for every floor above it."""
        return self.weight * fade ** max(0, self.common_floor - floor)


@dataclass(frozen=True, slots=True)
class SpecialTable:
    draws: int
    base: float
    per_floor: float
    fade: float
    deep_span: int
    spawns: tuple[SpecialSpawn, ...]

    def chance_per_draw(self, floor: int) -> float:
        return min(1.0, (self.base + self.per_floor * (floor - 1)) / self.draws)
