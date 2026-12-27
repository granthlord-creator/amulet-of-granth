"""
Classes or Structs:
    LeapBack: Finds the best place to land after a Disengage.

Purpose:
    This module saves the player a second click in a dangerous moment.
    The hero wants to be far from the enemy, but not beside another one.
    The preview shows the landing before the player agrees to it.

Description:
    LeapBack is stateless and looks at every free tile the hero can reach in a straight leap.
    Walls stop the leap, but it goes over enemies.
    With equal choices it goes straight back, so the result is easy to foresee.
"""

from __future__ import annotations

from aog.core.types import Point
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.systems.abilities.ability_targeting import AbilityTargeting
from aog.systems.ranged.constants import LEAP_BACK
from aog.world.blast_area import BlastArea
from aog.world.line_of_fire import LineOfFire


def _gap(a: Point, b: Point) -> int:
    return max(abs(a[0] - b[0]), abs(a[1] - b[1]))


class LeapBack:
    @staticmethod
    def landing(world: World, player: Entity, target: Entity) -> Point | None:
        here, foe = player.position.point, target.position.point
        back = tuple(h + (h - f) * LEAP_BACK for h, f in zip(here, foe))
        others = [m.position.point for m in world.monsters() if world.spotted(m)]
        best = None
        for tile in BlastArea.square(world.game_map, here, LEAP_BACK):
            if _gap(tile, foe) <= 1 or not AbilityTargeting.is_free(world, tile):
                continue
            if not LineOfFire.clear_shot(world.game_map, here, tile, LEAP_BACK):
                continue
            near = min(_gap(tile, other) for other in others) if others else 0
            off = (tile[0] - back[0]) ** 2 + (tile[1] - back[1]) ** 2
            rank = (near <= 1, -_gap(tile, foe), off, tile)
            best = rank if best is None else min(best, rank)
        return None if best is None else best[3]
