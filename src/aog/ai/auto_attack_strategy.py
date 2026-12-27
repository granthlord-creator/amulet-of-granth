"""
Classes or Structs:
    AutoAttackStrategy: Chooses a step towards, or an attack on, the nearest visible enemy.

Purpose:
    This module lets the player fight with one key.
    It picks the visible enemy with the shortest walking path and moves into it.
    It returns nothing when no enemy is in sight or none can be reached.

Description:
    AutoAttackStrategy implements the Strategy pattern and only chooses, never acts.
    Paths are found with PathFinder while other monsters block the way.
    The answer is an AutoDecision step or None, and the caller turns a step into a MoveCommand.
"""

from __future__ import annotations

from aog.ai.auto_decision import AutoDecision
from aog.ai.auto_explore_strategy import AutoExploreStrategy
from aog.ai.constants import UNREACHABLE_PATH_LENGTH
from aog.ai.path_finder import PathFinder
from aog.core.types import Point
from aog.ecs.entity import Entity
from aog.ecs.world import World


class AutoAttackStrategy:
    def decide(self, world: World) -> AutoDecision | None:
        player = world.player
        foes = AutoExploreStrategy.visible_monsters(world)
        if not foes:
            return None
        blocked = [m.position.point for m in world.monsters()]
        routes = {m.eid: self._route(world, player, m, blocked) for m in foes}
        best = min(foes, key=lambda m: (routes[m.eid][0], m.position.distance_to(player.position)))
        length, path = routes[best.eid]
        px, py = player.position.point
        if length == 1:
            return AutoDecision.step(best.position.x - px, best.position.y - py)
        if not path:
            return None
        nx, ny = path[0]
        return AutoDecision.step(nx - px, ny - py)

    @staticmethod
    def _route(
        world: World, player: Entity, foe: Entity, blocked: list[Point]
    ) -> tuple[int, list[Point]]:
        if foe.position.distance_to(player.position) == 1:
            return 1, []
        others = [point for point in blocked if point != foe.position.point]
        path = PathFinder.path(
            world.game_map.walkable, player.position.point, foe.position.point, others
        )
        return (len(path) if path else UNREACHABLE_PATH_LENGTH), path
