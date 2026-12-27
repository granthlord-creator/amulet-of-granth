"""
Classes or Structs:
    HealingEffect: Potion of Healing, restoring half of maximum health and curing poison.

Purpose:
    This module is the player's main way to recover in a fight.
    It heals half of your maximum health, scaled by race and class, and removes poison.
    Healing is capped at your maximum health.

Description:
    HealingEffect implements BaseItemEffect using the StatsSystem for health and modifiers.
    It clears the poison fields on the player's StatusComponent.
    An EntityHealedEvent with the amount drives the green particles.
"""

from __future__ import annotations

from aog.content import modifier_keys as mk
from aog.core.base_event import BaseEvent
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.events.entity_healed_event import EntityHealedEvent
from aog.systems.item_effects.base_item_effect import BaseItemEffect
from aog.systems.stats_system import StatsSystem


class HealingEffect(BaseItemEffect):
    def __init__(self, stats: StatsSystem) -> None:
        self._stats = stats

    def apply(
        self, world: World, player: Entity, target: tuple[int, ...], events: list[BaseEvent]
    ) -> None:
        max_hp = self._stats.max_hp(player)
        mods = self._stats.modifiers.of(player)
        power = max(0, 100 + mods.get(mk.HEALING_PCT) + mods.get(mk.POTION_POWER))
        power = power * (100 - mods.get(mk.PROUD)) // 100
        heal = min(max_hp - player.health.hp, max(1, max_hp * power // 200))
        player.health.hp += heal
        player.status.clear_poison()
        events.append(EntityHealedEvent(player.eid, heal))
