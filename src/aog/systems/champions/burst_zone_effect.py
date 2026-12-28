"""
Classes or Structs:
    BurstZoneEffect: The weakening burst a volatile Champion leaves behind.

Purpose:
    This module turns a volatile death into a reason to move instead of plain damage.
    Anyone who stays inside deals less damage for a while.
    Monsters are never affected, so the danger is always aimed at the hero.

Description:
    BurstZoneEffect is a Strategy registered in the ZoneEffectRegistry.
    Nothing happens while the zone waits, because the effect only comes when it expires.
    Statue and Mist Form protect against it like they do against blows.
"""

from __future__ import annotations

from aog.core.base_event import BaseEvent
from aog.ecs.entity import Entity
from aog.ecs.ground_zone import GroundZone
from aog.ecs.world import World
from aog.events.remains_burst_event import RemainsBurstEvent
from aog.events.status_applied_event import StatusAppliedEvent
from aog.systems.champions.constants import BURST_ZONE
from aog.systems.constants import BUFFS
from aog.systems.zones.base_zone_effect import BaseZoneEffect

WEAKENED = "weakened"


class BurstZoneEffect(BaseZoneEffect):
    key = BURST_ZONE

    def on_tick(
        self, world: World, zone: GroundZone, victim: Entity, events: list[BaseEvent]
    ) -> None:
        """The burst gives everyone time to leave."""

    def on_expire(self, world: World, zone: GroundZone, events: list[BaseEvent]) -> None:
        events.append(RemainsBurstEvent(*zone.tiles[len(zone.tiles) // 2]))
        for victim in world.party():
            if not zone.covers(victim.position.point):
                continue
            turns = BUFFS[WEAKENED].turns
            victim.status.buffs[WEAKENED] = turns
            events.append(StatusAppliedEvent(victim.eid, WEAKENED, turns))
            if not victim.is_echo:
                world.log(f"The burst weakens you for {turns} turns!")
