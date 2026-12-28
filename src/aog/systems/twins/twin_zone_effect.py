"""
Classes or Structs:
    TwinZoneEffect: Raises a fallen twin when its turns have run out.

Purpose:
    This module gives the player a visible clock for the second kill.
    The tile glows for as long as the fallen twin is being called.
    When the glow ends, the twin is back in the fight.

Description:
    TwinZoneEffect is a zone effect Strategy owned by the fallen twin itself.
    It rises on its own tile, or on a free one beside it when somebody stands there.
    Without any room it stays down for another turn.
"""

from __future__ import annotations

from aog.core.base_event import BaseEvent
from aog.core.types import Point
from aog.ecs.entity import Entity
from aog.ecs.ground_zone import GroundZone
from aog.ecs.world import World
from aog.events.status_applied_event import StatusAppliedEvent
from aog.systems.twins.constants import TWIN_ZONE
from aog.systems.twins.twin_rules import TwinRules
from aog.systems.zones.base_zone_effect import BaseZoneEffect


class TwinZoneEffect(BaseZoneEffect):
    key = TWIN_ZONE

    def on_tick(
        self, world: World, zone: GroundZone, victim: Entity, events: list[BaseEvent]
    ) -> None:
        """The glow itself harms nobody."""

    def on_turn(self, world: World, zone: GroundZone) -> None:
        if zone.turns_left <= 0 and self._room(world, zone.tiles[0]) is None:
            zone.turns_left = 1

    def on_expire(self, world: World, zone: GroundZone, events: list[BaseEvent]) -> None:
        twin, spot = world.actor(zone.owner_eid), self._room(world, zone.tiles[0])
        if twin is None or spot is None or not TwinRules.is_down(twin):
            return
        TwinRules.stand(twin)
        twin.position.move_to(*spot)
        twin.awareness.notice(world.player.position.point)
        events.append(StatusAppliedEvent(twin.eid, "risen", 0))
        if world.spotted(twin):
            world.log(f"The {twin.name} rises again!", heard=True)

    @staticmethod
    def _room(world: World, point: Point) -> Point | None:
        x, y = point
        spots = [(x + dx, y + dy) for dx in (0, -1, 1) for dy in (0, -1, 1)]
        for spot in spots:
            open_tile = world.game_map.in_bounds(*spot) and world.game_map.walkable[spot]
            if open_tile and world.blocker_at(*spot) is None:
                return spot
        return None
