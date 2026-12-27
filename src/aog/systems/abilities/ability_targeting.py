"""
Classes or Structs:
    AbilityTargeting: Picks targets and landing tiles for abilities without a cursor.

Purpose:
    This module lets abilities aim themselves at the obvious target.
    Ranged spells hit the nearest visible enemy and melee skills hit an adjacent one.
    Dashes and shadowsteps need a free tile beside their target, which is found here too.

Description:
    AbilityTargeting is a set of static queries over the World with no state of its own.
    Ties are broken by entity id, so the same world always picks the same target.
    That keeps abilities deterministic for replays, rewinds and peeking.
"""

from __future__ import annotations

from aog.core.types import Point
from aog.ecs.entity import Entity
from aog.ecs.world import World


class AbilityTargeting:
    @staticmethod
    def adjacent(world: World, player: Entity) -> list[Entity]:
        return [
            m
            for m in world.monsters()
            if world.spotted(m) and m.position.distance_to(player.position) == 1
        ]

    @classmethod
    def adjacent_at(cls, world: World, player: Entity, tile: Point | None) -> Entity | None:
        """The enemy next to the hero on exactly this tile."""
        foes = cls.adjacent(world, player)
        return next((m for m in foes if m.position.point == tile), None)

    @staticmethod
    def nearest_visible(
        world: World, player: Entity, max_range: int, min_range: int = 1
    ) -> Entity | None:
        candidates = [
            m
            for m in world.monsters()
            if world.spotted(m)
            and min_range <= m.position.distance_to(player.position) <= max_range
        ]
        if not candidates:
            return None
        return min(candidates, key=lambda m: (m.position.distance_to(player.position), m.eid))

    @staticmethod
    def visible_within(world: World, player: Entity, max_range: int) -> list[Entity]:
        return [
            m
            for m in world.monsters()
            if world.spotted(m) and m.position.distance_to(player.position) <= max_range
        ]

    @staticmethod
    def is_heavy(world: World, target: Entity) -> bool:
        """Bosses, Trolls and Ogres are too big to push or throw."""
        if target.monster is None:
            return False
        return target.monster.boss or world.content.monsters[target.monster.kind].heavy

    @staticmethod
    def is_free(world: World, point: Point) -> bool:
        x, y = point
        game_map = world.game_map
        return (
            game_map.in_bounds(x, y)
            and bool(game_map.walkable[x, y])
            and world.blocker_at(x, y) is None
        )

    @classmethod
    def landing_beside(
        cls, world: World, player: Entity, target: Entity, behind: bool
    ) -> Point | None:
        """A free tile next to the target, behind it or on the player's side when possible."""
        tx, ty = target.position.point
        px, py = player.position.point
        sx = (tx > px) - (tx < px)
        sy = (ty > py) - (ty < py)
        preferred = (tx + sx, ty + sy) if behind else (tx - sx, ty - sy)
        if cls.is_free(world, preferred):
            return preferred
        around = [
            (tx + dx, ty + dy)
            for dx in (-1, 0, 1)
            for dy in (-1, 0, 1)
            if (dx, dy) != (0, 0) and cls.is_free(world, (tx + dx, ty + dy))
        ]
        if not around:
            return None
        key = (
            (lambda p: -max(abs(p[0] - px), abs(p[1] - py)))
            if behind
            else (lambda p: max(abs(p[0] - px), abs(p[1] - py)))
        )
        return min(around, key=lambda p: (key(p), p))
