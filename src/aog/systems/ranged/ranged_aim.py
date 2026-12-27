"""
Classes or Structs:
    RangedAim: Checks an aimed shot and traces the path its missiles will fly.

Purpose:
    This module answers whether the tile under the mouse can be shot and how the missile flies.
    The preview overlay and the real shot must agree, so both use this one check.
    Every refusal comes with a short reason the overlay can show the player.

Description:
    RangedAim is a stateless helper over LineOfFire that returns the full flight path or a reason.
    The flight continues past the aimed tile up to the launcher's reach, so a miss keeps flying.
    Range uses the same king-move distance as movement, and unseen tiles cannot be aimed at.
"""

from __future__ import annotations

from aog.core.types import Point
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.systems.ranged.ranged_loadout import RangedLoadout
from aog.world.line_of_fire import LineOfFire

DEFAULT_REACH = 8


class RangedAim:
    @staticmethod
    def check(
        world: World, player: Entity, loadout: RangedLoadout, tile: Point, farther: int = 0
    ) -> tuple[tuple[Point, ...], str | None]:
        """The flight path and None when the shot is possible, else an empty path and a reason."""
        problem = loadout.problem
        if problem is not None or loadout.launcher is None:
            return (), problem or "No ranged weapon"
        start = player.position.point
        if tile == start:
            return (), "Aim at another tile"
        if not world.game_map.in_bounds(*tile) or not world.is_visible(*tile):
            return (), "You can't see there"
        reach = (loadout.launcher.reach or DEFAULT_REACH) + farther
        distance = max(abs(tile[0] - start[0]), abs(tile[1] - start[1]))
        if distance > reach:
            return (), f"Out of range ({distance}/{reach} tiles)"
        path = LineOfFire.trace(world.game_map, start, tile, reach)
        if tile not in path:
            return (), "No clear shot"
        return path, None
