"""
Classes or Structs:
    SpiralShape: Works out which tiles the spiral of cold covers at each step.

Purpose:
    This module turns a step number into one curling arm around a tile.
    The arm is thin and its turns lie apart, so there is always a way between them.
    Walls stop the cold like they stop a spell.

Description:
    SpiralShape is stateless, and the same centre and step always give the same tiles.
    A tile belongs to the arm when its distance fits its angle, and each step adds one tile.
    The arm grows out of the middle at first and leaves the middle free at the end.
"""

from __future__ import annotations

import math

from aog.core.types import Point
from aog.systems.cold_wave.constants import WAVE_BREATH, WAVE_GAP, WAVE_REACH
from aog.world.game_map import GameMap
from aog.world.line_of_fire import LineOfFire


class SpiralShape:
    @classmethod
    def tiles(cls, game_map: GameMap, center: Point, step: int) -> tuple[Point, ...]:
        """All tiles that the cold covers now, row by row."""
        x, y = center
        return tuple(
            (x + dx, y + dy)
            for dx, dy in cls.arm(step)
            if game_map.in_bounds(x + dx, y + dy)
            and bool(game_map.walkable[x + dx, y + dy])
            and LineOfFire.clear_shot(game_map, center, (x + dx, y + dy), WAVE_REACH)
        )

    @classmethod
    def arm(cls, step: int) -> list[Point]:
        """The tiles of the arm as steps away from the middle, as if there were no walls."""
        span = range(-WAVE_REACH, WAVE_REACH + 1)
        return [(dx, dy) for dy in span for dx in span if cls._covers(dx, dy, step)]

    @staticmethod
    def _covers(dx: int, dy: int, step: int) -> bool:
        far = math.hypot(dx, dy)
        if not 1 <= far < WAVE_REACH + 0.5 or not 0 <= step - round(far) <= WAVE_BREATH:
            return False
        curl = WAVE_GAP * math.atan2(dy, dx) / math.tau
        return round(far - step - curl, 6) % WAVE_GAP < 1
