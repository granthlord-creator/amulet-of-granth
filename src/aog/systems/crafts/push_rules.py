"""
Classes or Structs:
    PushRules: Throws an enemy back in a straight line.

Purpose:
    This module moves enemies away from a point, for blasts of wind and mighty roars.
    Trolls, Ogres and bosses are too heavy and stay where they are.
    Sharing the rule keeps every such push equally long and equally stopped by walls.

Description:
    PushRules is stateless and checks each tile on the way before it moves the enemy.
    The direction follows the line from the center through the enemy.
    One event with the start tile lets the pictures glide over the whole way.
"""

from __future__ import annotations

from aog.core.base_event import BaseEvent
from aog.core.types import Point
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.events.entity_moved_event import EntityMovedEvent
from aog.systems.abilities.ability_targeting import AbilityTargeting


class PushRules:
    @staticmethod
    def away(
        world: World, target: Entity, center: Point, tiles: int, events: list[BaseEvent]
    ) -> None:
        if not target.alive or AbilityTargeting.is_heavy(world, target):
            return
        x, y = start = target.position.point
        dx, dy = (x > center[0]) - (x < center[0]), (y > center[1]) - (y < center[1])
        for step in range(1, tiles + 1):
            spot = (x + dx * step, y + dy * step)
            if not AbilityTargeting.is_free(world, spot):
                break
            target.position.move_to(*spot)
        if target.position.point != start:
            events.append(EntityMovedEvent(target.eid, *start))
