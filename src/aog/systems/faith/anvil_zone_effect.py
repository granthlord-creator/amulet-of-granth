"""
Classes or Structs:
    AnvilZoneEffect: Takes the anvil away when its time is over.

Purpose:
    This module ends Set the Anvil.
    The tile must be free again in the same turn in which the anvil disappears.
    Without it, a forgotten anvil could wall the hero in.

Description:
    AnvilZoneEffect is a Strategy in the ZoneEffectRegistry.
    It does nothing to creatures, because nobody can stand in an anvil.
    Anvil does the work on the map.
"""

from __future__ import annotations

from aog.core.base_event import BaseEvent
from aog.ecs.entity import Entity
from aog.ecs.ground_zone import GroundZone
from aog.ecs.world import World
from aog.systems.faith.anvil import Anvil
from aog.systems.faith.constants import ANVIL
from aog.systems.zones.base_zone_effect import BaseZoneEffect


class AnvilZoneEffect(BaseZoneEffect):
    key = ANVIL

    def on_tick(
        self, world: World, zone: GroundZone, victim: Entity, events: list[BaseEvent]
    ) -> None:
        """Nobody stands inside an anvil."""

    def on_expire(self, world: World, zone: GroundZone, events: list[BaseEvent]) -> None:
        Anvil.settle(world)
        world.log("The anvil is gone. He needed it back.")
