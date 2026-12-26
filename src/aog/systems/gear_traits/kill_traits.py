"""
Classes or Structs:
    KillTraits: What worn gear gives a hero for every kill.

Purpose:
    This module rewards kills, whatever dealt the last bit of damage.
    Hungry weapons heal, and Springing boots make the next step free.
    Bodies that were raised again pay nothing, because they already did once.

Description:
    KillTraits is a small rule Service that DeathSystem calls when it pays out a kill.
    The reward always goes to the real hero, even if their Echo landed the blow.
    The springing buff waits until MoveCommand spends it.
"""

from __future__ import annotations

from aog.content import modifier_keys as mk
from aog.core.base_event import BaseEvent
from aog.ecs.entity import Entity
from aog.events.entity_healed_event import EntityHealedEvent
from aog.systems.gear_traits.constants import SPRINGING
from aog.systems.stats_system import StatsSystem


class KillTraits:
    def __init__(self, stats: StatsSystem) -> None:
        self._stats = stats

    def reward(self, player: Entity, events: list[BaseEvent]) -> None:
        mods = self._stats.modifiers.of(player)
        if mods.has(mk.SPRINGING):
            player.status.buffs[SPRINGING] = 1
        if not mods.has(mk.HUNGRY) or not player.alive:
            return
        most = self._stats.max_hp(player)
        healed = min(max(1, most * mods.get(mk.HUNGRY) // 100), most - player.health.hp)
        if healed > 0:
            player.health.hp += healed
            events.append(EntityHealedEvent(player.eid, healed))
