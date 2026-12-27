"""
Classes or Structs:
    None

Purpose:
    This module answers which way something lies on the map.
    Shields and watching eyes only work on one side, so facing has to mean the same everywhere.
    Eight directions are enough because every step in the game goes to one of eight neighbours.

Description:
    The toward function rounds the line between two tiles to the nearest of the eight directions.
    The in_front function is true for the direction faced and the two beside it.
    Both are pure functions on plain tuples, so any thread may call them.
"""

from __future__ import annotations

from aog.core.types import Point


def toward(source: Point, target: Point) -> Point:
    """The direction from one tile to another; (0, 0) when they are the same."""
    dx, dy = target[0] - source[0], target[1] - source[1]
    wide, tall = abs(dx), abs(dy)
    x = 0 if wide * 2 < tall else (dx > 0) - (dx < 0)
    y = 0 if tall * 2 < wide else (dy > 0) - (dy < 0)
    return x, y


def in_front(source: Point, facing: Point, target: Point) -> bool:
    x, y = toward(source, target)
    return facing[0] * x + facing[1] * y > 0
