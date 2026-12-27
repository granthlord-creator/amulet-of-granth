"""
Classes or Structs:
    ConduitZoneEffect: The crystal of a Conduit as a ground zone.

Purpose:
    This module lets the crystal stand on the floor and fade by itself.
    It does nothing to anyone who shares its tile.
    The log tells the player when it is gone.

Description:
    ConduitZoneEffect implements BaseZoneEffect and is registered by GameRules.
    The place of the crystal is read by Conduit.
    An Echo's crystal fades without a word.
"""

from __future__ import annotations

from aog.core.base_event import BaseEvent
from aog.ecs.entity import Entity
from aog.ecs.ground_zone import GroundZone
from aog.ecs.world import World
from aog.systems.elements.constants import CONDUIT
from aog.systems.zones.base_zone_effect import BaseZoneEffect


class ConduitZoneEffect(BaseZoneEffect):
    key = CONDUIT

    def on_tick(
        self, world: World, zone: GroundZone, victim: Entity, events: list[BaseEvent]
    ) -> None:
        """The crystal harms nobody."""

    def on_expire(self, world: World, zone: GroundZone, events: list[BaseEvent]) -> None:
        if zone.owner_eid == world.hero.eid:
            world.log("Your crystal crumbles.")
