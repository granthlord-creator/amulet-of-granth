"""
Classes or Structs:
    ChampionBook: Every trait and number needed to make Champions.

Purpose:
    This module keeps the balance of Champions in one place.
    How often they appear, how strong they are and what they can do all come from data.
    Later branches can raise the number of modifiers without new code.

Description:
    ChampionBook is a frozen slotted dataclass held by the ContentRegistry.
    The step method counts how many listed floors were reached, for bonuses that grow with depth.
    Traits are found by key, whichever of the two lists they belong to.
"""

from __future__ import annotations

from dataclasses import dataclass

from aog.content.champion_trait import ChampionTrait


@dataclass(frozen=True, slots=True)
class ChampionBook:
    health_pct: int
    hardy_health_pct: int
    xp_mult: int
    first_floor: int
    first_chance: float
    pack_chance: float
    modifier_count: int
    brutal_floors: tuple[int, ...]
    armored_floors: tuple[int, ...]
    never: tuple[str, ...]
    modifiers: tuple[ChampionTrait, ...]
    powers: tuple[ChampionTrait, ...]

    def trait(self, key: str) -> ChampionTrait:
        return next(t for t in (*self.modifiers, *self.powers) if t.key == key)

    @staticmethod
    def step(floors: tuple[int, ...], floor: int) -> int:
        """How many of the listed floors have been reached, at least one."""
        return max(1, sum(floor >= start for start in floors))
