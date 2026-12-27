"""
Classes or Structs:
    RiseZoneEffect: Lets a pile of bones stand up when its turns run out.

Purpose:
    This module counts the turns a fallen monster needs to rise.
    The glowing tile shows the player that the fight is not over.
    Destroying the bones first ends the count.

Description:
    RiseZoneEffect is a Strategy registered with the ZoneEffectRegistry.
    It finds its monster by the owner of the zone, so pushed bones still rise.
    BoneRules does the actual change back.
"""

from __future__ import annotations

from aog.core.base_event import BaseEvent
from aog.ecs.entity import Entity
from aog.ecs.ground_zone import GroundZone
from aog.ecs.world import World
from aog.events.status_applied_event import StatusAppliedEvent
from aog.systems.bones.bone_rules import BoneRules
from aog.systems.bones.constants import RISE_ZONE
from aog.systems.zones.base_zone_effect import BaseZoneEffect


class RiseZoneEffect(BaseZoneEffect):
    key = RISE_ZONE

    def on_tick(
        self, world: World, zone: GroundZone, victim: Entity, events: list[BaseEvent]
    ) -> None:
        """The bones only rattle."""

    def on_expire(self, world: World, zone: GroundZone, events: list[BaseEvent]) -> None:
        bones = world.actor(zone.owner_eid)
        if bones is None or not bones.alive or not BoneRules.is_pile(bones):
            return
        BoneRules.stand(bones)
        bones.awareness.notice(world.player.position.point)
        events.append(StatusAppliedEvent(bones.eid, "risen", 0))
        if world.spotted(bones):
            world.log(f"The {bones.name} stands up again!", heard=True)
