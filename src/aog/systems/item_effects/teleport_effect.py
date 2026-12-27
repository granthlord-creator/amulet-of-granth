"""
Classes or Structs:
    TeleportEffect: Scroll of Teleportation, moving the player to a random far spot.

Purpose:
    This module gives the player an emergency escape.
    The destination is random, free and more than ten tiles away.
    Stairs are never chosen, so you cannot teleport straight off the floor.

Description:
    TeleportEffect implements BaseItemEffect and draws the destination with the world's random
    stream.
    The field of view is recomputed through the injected FovSystem.
    An EntityTeleportedEvent with the old position lets the renderer burst at both ends.
"""

from __future__ import annotations

import numpy as np

from aog.core.base_event import BaseEvent
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.events.entity_teleported_event import EntityTeleportedEvent
from aog.systems.fov_system import FovSystem
from aog.systems.item_effects.base_item_effect import BaseItemEffect

MIN_TELEPORT_DISTANCE = 10


class TeleportEffect(BaseItemEffect):
    def __init__(self, fov: FovSystem) -> None:
        self._fov = fov

    def apply(
        self, world: World, player: Entity, target: tuple[int, ...], events: list[BaseEvent]
    ) -> None:
        game_map, position = world.game_map, player.position
        spots = [(int(x), int(y)) for x, y in zip(*np.nonzero(game_map.walkable))]
        spots = [
            p
            for p in spots
            if world.blocker_at(*p) is None
            and not game_map.is_stairs(*p)
            and max(abs(p[0] - position.x), abs(p[1] - position.y)) > MIN_TELEPORT_DISTANCE
        ]
        if not spots:
            return
        events.append(EntityTeleportedEvent(player.eid, position.x, position.y))
        position.move_to(*spots[world.rng.randrange(len(spots))])
        self._fov.update(world)
        world.log("Space folds around you. You are somewhere else.")
