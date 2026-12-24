"""
Classes or Structs:
    None

Purpose:
    This module works out the tiles a sweeping blow or a spilled brazier covers.
    The shape is wide enough to matter but can be left with a single step.
    Sharing it keeps the danger marks and the rules in agreement.

Description:
    The fan holds the tile ahead, its neighbours on the ring and the tile behind it.
    Directions are unit steps, so diagonal fans work like straight ones.
    The function is pure and knows nothing about maps or creatures.
"""

from __future__ import annotations

from aog.core.types import Point

RING: tuple[Point, ...] = ((0, -1), (1, -1), (1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1))


def fan_tiles(origin: Point, direction: Point, spread: int = 1) -> tuple[Point, ...]:
    """The tiles around the origin up to `spread` ring steps off, and one more straight ahead."""
    x, y = origin
    at = RING.index(direction)
    near = [RING[(at + turn) % len(RING)] for turn in range(-spread, spread + 1)]
    far = (x + 2 * direction[0], y + 2 * direction[1])
    return (*((x + dx, y + dy) for dx, dy in near), far)
