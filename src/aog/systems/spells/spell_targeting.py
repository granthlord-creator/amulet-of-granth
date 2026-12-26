"""
Classes or Structs:
    SpellTargeting: Works out the path, area and victims of a spell aimed at a tile.

Purpose:
    This module answers where a spell would go before it is cast and whom it would strike.
    The targeting overlay draws its answers, and casting uses the very same answers.
    Instant spells need the aimed tile in sight and range, and walls stop every area.

Description:
    SpellTargeting is a stateless helper with one method per question.
    Projectile paths come from LineOfFire, and areas are squares that BlastArea cuts at walls.
    Victims are the caster's enemies inside the area, listed in entity id order.
"""

from __future__ import annotations

from aog.content.spell_template import SpellTemplate
from aog.core.types import Point
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.systems.elements.conduit import Conduit
from aog.systems.spells.spell_harm import SpellHarm
from aog.systems.targeting.target_preview import TargetPreview
from aog.world.blast_area import BlastArea
from aog.world.line_of_fire import LineOfFire


class SpellTargeting:
    @staticmethod
    def reach(a: Point, b: Point) -> int:
        return max(abs(a[0] - b[0]), abs(a[1] - b[1]))

    @staticmethod
    def square(
        world: World, center: Point, radius: int, origin: Point | None = None
    ) -> tuple[Point, ...]:
        """The tiles an area reaches; walls stop it, and origin tells its side of a wall."""
        game_map = world.game_map
        tiles = BlastArea.square(game_map, center, radius, origin)
        return tuple(tile for tile in tiles if game_map.walkable[tile])

    @classmethod
    def origin(cls, world: World, caster: Entity, t: SpellTemplate, tile: Point) -> Point:
        """Where the spell starts: at the caster, or at the crystal of a Conduit."""
        here = caster.position.point
        if t.shape in ("self", "tile"):
            return here
        if t.is_projectile:
            return Conduit.muzzle(world, caster, tile, t.range)
        crystal = Conduit.tile(world, caster)
        near = crystal is not None and (t.is_self_cast or cls.reach(crystal, tile) <= t.range)
        return crystal if crystal is not None and near else here

    @classmethod
    def path(
        cls, world: World, caster: Entity, t: SpellTemplate, tile: Point
    ) -> tuple[Point, ...]:
        start = cls.origin(world, caster, t, tile)
        traced = LineOfFire.trace(world.game_map, start, tile, t.range)
        return traced if t.pierce else LineOfFire.until(traced, tile)

    def area(
        self, world: World, caster: Entity, t: SpellTemplate, tile: Point
    ) -> tuple[Point, ...]:
        if t.is_projectile:
            path = self.path(world, caster, t, tile)
            return self.square(world, path[-1], t.burst) if path and t.burst else ()
        if t.shape in ("self", "self_area"):
            return self.square(world, self.origin(world, caster, t, tile), t.radius)
        if t.shape == "single" or t.shape == "tile":
            return (tile,)
        return self.square(world, tile, t.radius, self.origin(world, caster, t, tile))

    @staticmethod
    def problem(world: World, caster: Entity, t: SpellTemplate, tile: Point) -> str | None:
        """Why the spell cannot be aimed at tile, or None when the aim is fine."""
        if t.is_self_cast:
            return None
        x, y = tile
        game_map = world.game_map
        if not game_map.in_bounds(x, y) or tile == caster.position.point:
            return "Pick a target"
        if t.is_projectile:
            return None if SpellTargeting.path(world, caster, t, tile) else "No line of fire"
        if SpellTargeting.reach(SpellTargeting.origin(world, caster, t, tile), tile) > t.range:
            return "Out of range"
        if caster.is_player and not world.is_visible(x, y):
            return "Can't see there"
        if t.shape == "single":
            target = world.blocker_at(x, y)
            return None if target and SpellHarm.is_enemy(caster, target) else "No enemy there"
        if t.shape == "tile" and (not game_map.walkable[x, y] or world.blocker_at(x, y)):
            return "Blocked"
        return None

    def preview(self, world: World, caster: Entity, t: SpellTemplate, tile: Point) -> TargetPreview:
        reason = self.problem(world, caster, t, tile)
        path = self.path(world, caster, t, tile) if t.is_projectile else ()
        area = self.area(world, caster, t, tile)
        return TargetPreview(path, area, reason is None, reason or "", t.color)

    def victims(self, world: World, caster: Entity, t: SpellTemplate, tile: Point) -> list[Entity]:
        if t.shape == "single":
            target = world.blocker_at(*tile)
            return [target] if target is not None and SpellHarm.is_enemy(caster, target) else []
        if t.shape in ("self", "tile"):
            return []
        area = set(self.area(world, caster, t, tile))
        return [e for e in SpellHarm.enemies(world, caster) if e.position.point in area]
