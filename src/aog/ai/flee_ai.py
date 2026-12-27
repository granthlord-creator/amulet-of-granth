"""
Classes or Structs:
    FleeAi: Moves a frightened monster away from the player.

Purpose:
    This module gives War Cry and similar fear effects something to do.
    A frightened monster runs instead of attacking until the fear wears off.
    A monster with nowhere to run fights back, so corners stay dangerous.

Description:
    FleeAi implements the BaseMonsterAi Strategy and is chosen by ChaseAi while fear lasts.
    It tries the eight neighbouring tiles and steps to the free one farthest from the player.
    When no step increases the distance it returns False so the caller can attack instead.
"""

from __future__ import annotations

from aog.ai.base_monster_ai import BaseMonsterAi
from aog.core.base_event import BaseEvent
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.events.entity_moved_event import EntityMovedEvent
from aog.systems.crafts.light_chains import LightChains

NEIGHBOURS = tuple((dx, dy) for dx in (-1, 0, 1) for dy in (-1, 0, 1) if (dx, dy) != (0, 0))


class FleeAi(BaseMonsterAi):
    def act(self, world: World, monster: Entity, events: list[BaseEvent]) -> None:
        self.try_flee(world, monster, events)

    @staticmethod
    def try_flee(world: World, monster: Entity, events: list[BaseEvent]) -> bool:
        position, player = monster.position, world.player.position
        best, best_distance = None, position.distance_to(player)
        for dx, dy in NEIGHBOURS:
            x, y = position.x + dx, position.y + dy
            if not world.game_map.in_bounds(x, y) or not world.game_map.walkable[x, y]:
                continue
            if world.blocker_at(x, y) is not None or LightChains.holds(world, monster, (x, y)):
                continue
            distance = max(abs(x - player.x), abs(y - player.y))
            if distance > best_distance:
                best, best_distance = (x, y), distance
        if best is None:
            return False
        events.append(EntityMovedEvent(monster.eid, position.x, position.y))
        position.move_to(*best)
        return True
