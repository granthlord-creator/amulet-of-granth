"""
Classes or Structs:
    LayOnHandsAbility: Paladin ability that heals half of maximum health and cures afflictions.

Purpose:
    This module gives the paladin a strong but limited heal.
    It can be used twice per floor, so it rewards saving it for the worst moment.
    It also cures poison and bleeding, which pairs well with long fights.

Description:
    LayOnHandsAbility implements the BaseAbility Strategy with two uses per floor.
    The heal goes through CombatSystem so it raises the usual healing event.
    It takes a normal move of time from the injected StatsSystem.
"""

from __future__ import annotations

from aog.core.base_event import BaseEvent
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.systems.abilities.base_ability import BaseAbility
from aog.systems.combat_system import CombatSystem
from aog.systems.stats_system import StatsSystem

LAY_ON_HANDS_PCT = 50


class LayOnHandsAbility(BaseAbility):
    key = "lay_on_hands"
    display_name = "Lay on Hands"
    per_floor = 2
    description = "Lay on Hands: heal 50% and cure poison and bleeding (2 per floor)"
    glyph = "LH"
    icon_color = (120, 230, 140)

    def __init__(self, combat: CombatSystem, stats: StatsSystem) -> None:
        self._combat = combat
        self._stats = stats

    def activate(self, world: World, player: Entity, events: list[BaseEvent]) -> int:
        player.status.clear_poison()
        player.status.clear_bleed()
        amount = max(1, self._stats.max_hp(player) * LAY_ON_HANDS_PCT // 100)
        healed = self._combat.heal(player, amount, events)
        world.log(f"Warm light mends you for {healed}.")
        return self._stats.move_time(player)
