"""
Classes or Structs:
    PurityEffect: Potion of Purity, curing poison and bleeding and healing a little.

Purpose:
    This module is the answer to the Deathadder and the Hunter.
    It removes both poison and bleeding at once.
    It also restores a fifth of your maximum health.

Description:
    PurityEffect implements BaseItemEffect using the injected StatsSystem for maximum health.
    It clears both the poison and the bleed fields of the StatusComponent.
    An EntityHealedEvent and a log line report the cure.
"""

from __future__ import annotations

from aog.core.base_event import BaseEvent
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.events.entity_healed_event import EntityHealedEvent
from aog.systems.item_effects.base_item_effect import BaseItemEffect
from aog.systems.stats_system import StatsSystem


class PurityEffect(BaseItemEffect):
    def __init__(self, stats: StatsSystem) -> None:
        self._stats = stats

    def apply(
        self, world: World, player: Entity, target: tuple[int, ...], events: list[BaseEvent]
    ) -> None:
        max_hp = self._stats.max_hp(player)
        heal = min(max_hp - player.health.hp, max(1, max_hp // 5))
        player.health.hp += heal
        player.status.clear_poison()
        player.status.clear_bleed()
        events.append(EntityHealedEvent(player.eid, heal))
        world.log("You feel clean.")
