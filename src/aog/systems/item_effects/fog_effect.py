"""
Classes or Structs:
    FogEffect: Scroll of Fog, filling the area around the player with sight-blocking fog.

Purpose:
    This module gives the player a way to break line of sight.
    Fog covers the three by three area around you for twelve turns.
    Nothing sees in or out, so monsters lose track of you.

Description:
    FogEffect implements BaseItemEffect and adds walkable neighbour tiles to the world's FogField.
    The field of view is recomputed at once through the injected FovSystem.
    The StatusSystem counts the fog down every turn.
"""

from __future__ import annotations

from aog.core.base_event import BaseEvent
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.events.fog_released_event import FogReleasedEvent
from aog.systems.constants import FOG_TURNS
from aog.systems.fov_system import FovSystem
from aog.systems.item_effects.base_item_effect import BaseItemEffect


class FogEffect(BaseItemEffect):
    def __init__(self, fov: FovSystem) -> None:
        self._fov = fov

    def apply(
        self, world: World, player: Entity, target: tuple[int, ...], events: list[BaseEvent]
    ) -> None:
        game_map = world.game_map
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                point = (player.position.x + dx, player.position.y + dy)
                if game_map.in_bounds(*point) and game_map.walkable[point]:
                    world.fog.add(point, FOG_TURNS)
        self._fov.update(world)
        events.append(FogReleasedEvent(player.eid))
        world.log("Thick fog billows out around you.")
