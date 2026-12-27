"""
Classes or Structs:
    BaseGroundAbility: Base class for abilities thrown at a 3x3 patch of floor.

Purpose:
    This module shares the aiming rules of everything the Rogue scatters on the ground.
    The middle of the patch must be floor that the hero can see and reach.
    No enemy is needed, because such tools also cover a retreat.

Description:
    BaseGroundAbility extends BaseTargetedAbility and supplies the preview.
    The patch comes from BlastArea, so it never leaks through a wall.
    Subclasses say what lands there and which tile the quick key picks.
"""

from __future__ import annotations

from aog.core.types import Point
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.systems.abilities.base_targeted_ability import BaseTargetedAbility
from aog.systems.targeting.target_preview import TargetPreview
from aog.world.blast_area import BlastArea
from aog.world.line_of_fire import LineOfFire

PATCH_RADIUS = 1


class BaseGroundAbility(BaseTargetedAbility):
    def unavailable(self, world: World, player: Entity) -> str | None:
        return None

    def patch(self, world: World, player: Entity, tile: Point) -> tuple[Point, ...]:
        """The tiles that are covered when the hero aims at this one."""
        return BlastArea.square(world.game_map, tile, PATCH_RADIUS)

    def preview(self, world: World, player: Entity, tile: Point) -> TargetPreview:
        start = player.position.point
        if not world.game_map.in_bounds(*tile) or not world.is_visible(*tile):
            return TargetPreview(reason="You can't see there")
        if not world.game_map.walkable[tile]:
            return TargetPreview(reason="There is no floor")
        if max(abs(tile[0] - start[0]), abs(tile[1] - start[1])) > self.max_range:
            return TargetPreview(reason="Too far away")
        path = LineOfFire.trace(world.game_map, start, tile, self.max_range)
        area = self.patch(world, player, tile)
        return TargetPreview(LineOfFire.until(path, tile), area, True, color=self.icon_color)
