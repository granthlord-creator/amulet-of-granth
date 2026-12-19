"""
Classes or Structs:
    LineOfFire: Traces the straight path a projectile or beam takes across the map.

Purpose:
    This module decides which tiles an arrow, bolt or beam passes through.
    Ranged weapons, spells and monster casters all share the same straight-line rules.
    Walls stop the line, so nobody can shoot through solid rock.

Description:
    LineOfFire uses Bresenham's line algorithm from tcod and extends it past the aimed tile.
    The trace stops before the first tile that is not transparent or out of bounds.
    It is a stateless helper with static methods, so it is safe to call from any thread.
"""

from __future__ import annotations

import tcod

from aog.core.types import Point
from aog.world.game_map import GameMap


class LineOfFire:
    @staticmethod
    def trace(game_map: GameMap, start: Point, aim: Point, max_range: int) -> tuple[Point, ...]:
        """Tiles from start (excluded) through aim and beyond, up to max_range, stopping at walls."""
        sx, sy = start
        ax, ay = aim
        if (ax, ay) == (sx, sy) or max_range <= 0:
            return ()
        dx, dy = ax - sx, ay - sy
        reach = max(abs(dx), abs(dy))
        scale = max(1, -(-max_range // reach))
        far = (sx + dx * scale, sy + dy * scale)
        out: list[Point] = []
        for x, y in tcod.los.bresenham((sx, sy), far).tolist()[1:]:
            if len(out) >= max_range:
                break
            if not game_map.in_bounds(x, y) or not bool(game_map.transparent[x, y]):
                break
            out.append((x, y))
        return tuple(out)

    @staticmethod
    def until(path: tuple[Point, ...], aim: Point) -> tuple[Point, ...]:
        """The part of a traced path that ends at the aimed tile, or the whole path if missed."""
        if aim in path:
            return path[: path.index(aim) + 1]
        return path

    @classmethod
    def clear_shot(cls, game_map: GameMap, start: Point, aim: Point, max_range: int) -> bool:
        """True when the line from start reaches the aimed tile within range."""
        return aim in cls.trace(game_map, start, aim, max_range)
