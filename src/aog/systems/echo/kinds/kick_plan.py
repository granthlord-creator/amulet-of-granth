"""
Classes or Structs:
    KickPlan: Works out whom the copies of a Monk strike and where they kick everybody.

Purpose:
    This module plans the Thousand Fists before anyone moves.
    Copies pick different enemies first, and copies that are left over double up.
    The enemies must be able to fly to the spot in a clear line, so walls still protect them.

Description:
    KickPlan is stateless and only reads the world the hero sees.
    The usual spot is the free tile that is closest to all targets together.
    Ties are broken by coordinates and entity numbers, so a replay plans the same.
"""

from __future__ import annotations

from collections.abc import Sequence

from aog.core.types import Point
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.systems.abilities.ability_targeting import AbilityTargeting
from aog.systems.constants import SIGHT_RADIUS
from aog.systems.echo.constants import KICK_REACH
from aog.world.line_of_fire import LineOfFire


def _gap(a: Point, b: Point) -> int:
    return max(abs(a[0] - b[0]), abs(a[1] - b[1]))


class KickPlan:
    @staticmethod
    def targets(world: World, copies: int) -> list[Entity]:
        """One enemy for each copy, the nearest first; the toughest get the spare copies."""
        hero = world.hero.position
        seen = [
            m
            for m in world.monsters()
            if world.spotted(m) and m.position.distance_to(hero) <= SIGHT_RADIUS
        ]
        seen.sort(key=lambda m: (m.position.distance_to(hero), m.eid))
        chosen = seen[:copies]
        tough = sorted(chosen, key=lambda m: (-m.health.hp, m.eid))
        spare = copies - len(chosen)
        return chosen + [tough[i % len(tough)] for i in range(spare)] if tough else []

    @staticmethod
    def flies(world: World, foe: Entity, spot: Point) -> bool:
        """Whether a kick can carry this enemy to the spot."""
        if AbilityTargeting.is_heavy(world, foe):
            return False
        here = foe.position.point
        return here == spot or LineOfFire.clear_shot(world.game_map, here, spot, KICK_REACH)

    @classmethod
    def spot(cls, world: World, foes: Sequence[Entity]) -> Point | None:
        """The tile in the middle of the targets, away from the hero when there is a choice."""
        xs = [m.position.x for m in foes]
        ys = [m.position.y for m in foes]
        if not xs:
            return None
        hero = world.hero.position.point
        best: tuple[int, int, int, Point] | None = None
        for x in range(min(xs) - 1, max(xs) + 2):
            for y in range(min(ys) - 1, max(ys) + 2):
                if not AbilityTargeting.is_free(world, (x, y)):
                    continue
                missed = sum(not cls.flies(world, foe, (x, y)) for foe in foes)
                way = sum(_gap(foe.position.point, (x, y)) for foe in foes)
                rank = (missed, way, -_gap(hero, (x, y)), (x, y))
                best = rank if best is None else min(best, rank)
        return None if best is None else best[3]

    @staticmethod
    def landing(world: World, spot: Point, reach: int = 2) -> Point | None:
        """The free tile closest to the spot, because only one body fits on it."""
        x, y = spot
        around = [
            (x + dx, y + dy)
            for dx in range(-reach, reach + 1)
            for dy in range(-reach, reach + 1)
        ]
        free = [t for t in around if AbilityTargeting.is_free(world, t)]
        return min(free, key=lambda t: (_gap(t, spot), t), default=None)
