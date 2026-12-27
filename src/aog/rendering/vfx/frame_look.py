"""
Classes or Structs:
    FrameLook: How one frame of an effect should be turned, cut and coloured.

Purpose:
    The same frame can fly left, bleed green or stop at a wall.
    This record names one such look, so that it can be cached under it.
    Angles are rounded to keep the number of looks small.

Description:
    FrameLook is a frozen slotted dataclass that is hashable.
    The turned factory rounds an angle to the nearest of twenty-four directions.
    Reach cuts the picture at a length in art pixels, and bloodless leaves out painted wounds.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

from aog.core.types import Color

DIRECTIONS = 24


@dataclass(frozen=True, slots=True)
class FrameLook:
    turn: int = 0
    mirrored: bool = False
    tint: Color | None = None
    reach: int = 0
    bloodless: bool = False

    @classmethod
    def turned(cls, angle: float, mirrored: bool = False, reach: int = 0) -> FrameLook:
        return cls(round(angle / math.tau * DIRECTIONS) % DIRECTIONS, mirrored, None, reach)

    @property
    def degrees(self) -> float:
        return -self.turn * 360 / DIRECTIONS
