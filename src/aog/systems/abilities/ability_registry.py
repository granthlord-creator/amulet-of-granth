"""
Classes or Structs:
    AbilityRegistry: Lookup from ability key to its Strategy instance.

Purpose:
    This module lists the abilities the player can use.
    Commands, the hotbar and the world's cooldown table all need the same list.
    New abilities are added here once.

Description:
    AbilityRegistry builds each BaseAbility with its injected systems.
    The get method returns an ability or None for unknown keys.
    The keys property preserves hotbar order.
"""

from __future__ import annotations

from aog.systems.abilities.base_ability import BaseAbility
from aog.systems.abilities.cleave_ability import CleaveAbility
from aog.systems.abilities.second_wind_ability import SecondWindAbility
from aog.systems.combat_system import CombatSystem
from aog.systems.stats_system import StatsSystem


class AbilityRegistry:
    def __init__(self, combat: CombatSystem, stats: StatsSystem) -> None:
        abilities: list[BaseAbility] = [CleaveAbility(combat, stats), SecondWindAbility(stats)]
        self._by_key = {a.key: a for a in abilities}

    def get(self, key: str) -> BaseAbility | None:
        return self._by_key.get(key)

    @property
    def keys(self) -> tuple[str, ...]:
        return tuple(self._by_key)
