"""
Classes or Structs:
    SpellTargeting: Works out the path, area and victims of a spell aimed at a tile.

Purpose:
    This module answers where a spell would go before it is cast and whom it would strike.
    The targeting overlay draws its answers, and casting uses the very same answers.
    Instant spells ignore walls in between but still need the aimed tile in sight and range.

Description:
    SpellTargeting is a stateless helper with one method per question.
    Projectile paths come from LineOfFire, and areas are squares of the spell's radius.
    Victims are the caster's enemies inside the area, listed in entity id order.
"""

from __future__ import annotations

from aog.content.spell_template import SpellTemplate
from aog.core.types import Point
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.systems.spells.spell_harm import SpellHarm
from aog.systems.targeting.target_preview import TargetPreview
from aog.world.line_of_fire import LineOfFire


class SpellTargeting:
    @staticmethod
    def reach(a: Point, b: Point) -> int:
        return max(abs(a[0] - b[0]), abs(a[1] - b[1]))

    @staticmethod
    def square(world: World, center: Point, radius: int) -> tuple[Point, ...]:
        cx, cy = center
        game_map = world.game_map
        return tuple(
            (x, y)
            for y in range(cy - radius, cy + radius + 1)
            for x in range(cx - radius, cx + radius + 1)
            if game_map.in_bounds(x, y) and bool(game_map.walkable[x, y])
        )

    @staticmethod
    def path(world: World, caster: Entity, t: SpellTemplate, tile: Point) -> tuple[Point, ...]:
        traced = LineOfFire.trace(world.game_map, caster.position.point, tile, t.range)
        return traced if t.pierce else LineOfFire.until(traced, tile)

    def area(
        self, world: World, caster: Entity, t: SpellTemplate, tile: Point
    ) -> tuple[Point, ...]:
        if t.is_projectile:
            path = self.path(world, caster, t, tile)
            return self.square(world, path[-1], t.burst) if path and t.burst else ()
        if t.shape in ("self", "self_area"):
            return self.square(world, caster.position.point, t.radius)
        if t.shape == "single" or t.shape == "tile":
            return (tile,)
        return self.square(world, tile, t.radius)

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
        if SpellTargeting.reach(caster.position.point, tile) > t.range:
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
