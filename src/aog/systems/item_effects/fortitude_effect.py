"""
Classes or Structs:
    FortitudeEffect: Potion of Fortitude, adding one point of Vitality for good.

Purpose:
    This module is the rare permanent upgrade among the potions.
    One more Vitality raises maximum health for the rest of the run.
    Current health rises with it so the gain is felt at once.

Description:
    FortitudeEffect implements BaseItemEffect and changes the ProgressionComponent stats.
    Current health increases by the health that one Vitality point grants.
    An EntityHealedEvent shows the gain.
"""

from __future__ import annotations

from aog.core.base_event import BaseEvent
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.events.entity_healed_event import EntityHealedEvent
from aog.systems.item_effects.base_item_effect import BaseItemEffect
from aog.systems.stats_system import StatsSystem


class FortitudeEffect(BaseItemEffect):
    def __init__(self, stats: StatsSystem) -> None:
        self._stats = stats

    def apply(
        self, world: World, player: Entity, target: tuple[int, ...], events: list[BaseEvent]
    ) -> None:
        assert player.progression is not None
        before, stats = self._stats.max_hp(player), player.progression.stats
        stats["vit"] = stats.get("vit", 0) + 1
        gained = max(1, self._stats.max_hp(player) - before)
        player.health.hp += gained
        events.append(EntityHealedEvent(player.eid, gained))
        self._stats.clamp_hp(player)
        world.log("You feel tougher. +1 Vitality, for good.")
