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
from aog.ecs.world import World
from aog.events.entity_healed_event import EntityHealedEvent
from aog.events.monster_noticed_event import MonsterNoticedEvent
from aog.systems.gear_traits.constants import BOAST_SHARE, SPRINGING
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

    def boast(self, world: World, player: Entity, events: list[BaseEvent]) -> None:
        """A Boastful weapon tells half the floor about its kill."""
        if not self._stats.modifiers.of(player).has(mk.BOASTFUL):
            return
        reach = world.game_map.walkable.shape[0] // BOAST_SHARE
        for monster in world.monsters():
            near = monster.position.distance_to(player.position) <= reach
            if near and not monster.awareness.aware:
                monster.awareness.notice(player.position.point)
                events.append(MonsterNoticedEvent(monster.eid))
        world.log("Your weapon boasts loudly about the kill.")
