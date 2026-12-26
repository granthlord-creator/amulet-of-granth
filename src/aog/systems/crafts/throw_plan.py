"""
Classes or Structs:
    ThrowPlan: Frozen outcome of a throw that has not happened yet.
    ThrowPlanner: Works out how a Monk's throw ends, and where everybody lands.

Purpose:
    This module decides what a throw at a chosen tile would do.
    The aiming preview and the ability read the same plan, so the player sees the truth.
    Enemies too heavy to lift make the Monk vault over them instead.

Description:
    ThrowPlanner is a stateless rule class that returns a ThrowPlan, or a reason against it.
    The player names the enemy to throw, unless only one stands next to the hero.
    An occupied tile means that the thrown enemy lands beside whoever stands there.
"""

from __future__ import annotations

from dataclasses import dataclass

from aog.core.types import Point
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.systems.abilities.ability_targeting import AbilityTargeting

THROW_RANGE = 3


def _gap(a: Point, b: Point) -> int:
    return max(abs(a[0] - b[0]), abs(a[1] - b[1]))


@dataclass(frozen=True, slots=True)
class ThrowPlan:
    thrown: Entity
    landing: Point
    struck: Entity | None = None
    vault: bool = False


class ThrowPlanner:
    @classmethod
    def plan(
        cls, world: World, player: Entity, tile: Point, source: Point | None = None
    ) -> ThrowPlan | str:
        """The throw of the enemy on `source` to this tile, or a short reason against it."""
        thrown = cls._chosen(world, player, source)
        if isinstance(thrown, str):
            return thrown
        if not world.game_map.in_bounds(*tile) or not world.is_visible(*tile):
            return "You can't see there"
        there = world.blocker_at(*tile)
        if there is not None and there.is_player:
            return "Choose where to throw"
        if AbilityTargeting.is_heavy(world, thrown):
            return cls._vault(world, player, thrown)
        if there is thrown:
            return "Choose where it should land"
        start = thrown.position.point
        if _gap(start, tile) > THROW_RANGE:
            return "Too far to throw"
        if there is None:
            if not world.game_map.walkable[tile]:
                return "There is a wall"
            return ThrowPlan(thrown, tile)
        return ThrowPlan(thrown, cls._beside(world, there, start), there)

    @staticmethod
    def _chosen(world: World, player: Entity, source: Point | None) -> Entity | str:
        """The enemy on the source tile; nobody has to be named when only one is in reach."""
        foes = AbilityTargeting.adjacent(world, player)
        if not foes:
            return "No enemy in reach"
        if source is None:
            return foes[0] if len(foes) == 1 else "Choose an enemy next to you"
        chosen = (m for m in foes if m.position.point == source)
        return next(chosen, "Choose an enemy next to you")

    @staticmethod
    def _beside(world: World, struck: Entity, start: Point) -> Point:
        """The free tile next to the struck enemy that is closest to the start."""
        x, y = struck.position.point
        spots = [
            (x + dx, y + dy)
            for dx in (-1, 0, 1)
            for dy in (-1, 0, 1)
            if AbilityTargeting.is_free(world, (x + dx, y + dy))
        ]
        if _gap(start, (x, y)) == 1:
            spots.append(start)
        return min(spots, key=lambda p: (_gap(p, start), p), default=start)

    @staticmethod
    def _vault(world: World, player: Entity, target: Entity) -> ThrowPlan | str:
        landing = AbilityTargeting.landing_beside(world, player, target, behind=True)
        if landing is None:
            return "No room behind it"
        return ThrowPlan(target, landing, vault=True)

    @classmethod
    def best_tile(
        cls, world: World, player: Entity, source: Point | None = None
    ) -> Point | None:
        """The quick choice: into another enemy, else as far away as possible."""
        thrown = cls._chosen(world, player, source)
        if isinstance(thrown, str):
            return None
        if AbilityTargeting.is_heavy(world, thrown):
            return thrown.position.point
        for other in sorted(world.monsters(), key=lambda m: (m.health.hp, m.eid)):
            tile = other.position.point
            plan = cls.plan(world, player, tile, source) if world.spotted(other) else ""
            if isinstance(plan, ThrowPlan):
                return tile
        (px, py), (x, y) = player.position.point, thrown.position.point
        for steps in range(THROW_RANGE, 0, -1):
            tile = (x + (x - px) * steps, y + (y - py) * steps)
            if isinstance(cls.plan(world, player, tile, source), ThrowPlan):
                return tile
        return None
