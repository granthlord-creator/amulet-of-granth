"""
Classes or Structs:
    BlinkEffect: Scroll of Blink, teleporting the player to a chosen visible tile.

Purpose:
    This module gives the player a precise short-range teleport.
    The target must be a visible, walkable, empty tile other than the one you stand on.
    Reading it without choosing a spot wastes the scroll.

Description:
    BlinkEffect implements BaseItemEffect and overrides is_valid_target for an x and y pair.
    Applying it moves the player and recomputes the field of view.
    An EntityTeleportedEvent with the old position drives the visual effect.
"""

from __future__ import annotations

from aog.core.base_event import BaseEvent
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.events.entity_teleported_event import EntityTeleportedEvent
from aog.systems.fov_system import FovSystem
from aog.systems.item_effects.base_item_effect import BaseItemEffect


class BlinkEffect(BaseItemEffect):
    def __init__(self, fov: FovSystem) -> None:
        self._fov = fov

    def is_valid_target(
        self, world: World, player: Entity, bag_index: int, target: tuple[int, ...]
    ) -> bool:
        if not target:
            return True
        x, y = target[0], target[1]
        game_map = world.game_map
        return (
            game_map.in_bounds(x, y)
            and world.is_visible(x, y)
            and bool(game_map.walkable[x, y])
            and world.blocker_at(x, y) is None
            and (x, y) != player.position.point
        )

    def apply(
        self, world: World, player: Entity, target: tuple[int, ...], events: list[BaseEvent]
    ) -> None:
        if not target:
            world.log("The scroll crumbles. You didn't pick a spot.")
            return
        position = player.position
        events.append(EntityTeleportedEvent(player.eid, position.x, position.y))
        position.move_to(target[0], target[1])
        self._fov.update(world)
        world.log("You blink.")
