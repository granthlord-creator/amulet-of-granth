"""
Classes or Structs:
    FogField: Tiles covered by magical fog and the turns each has left.

Purpose:
    This module stores the clouds left by a Scroll of Fog.
    Fogged tiles block sight in both directions until they clear.
    Fog belongs to the world state so rewinding brings it back exactly.

Description:
    FogField wraps a dictionary from tile to remaining turns.
    The tick method counts every tile down and reports when the last cloud is gone.
    FovSystem treats fogged tiles as opaque when it computes the field of view.
"""

from __future__ import annotations

from collections.abc import Iterator

from aog.core.types import Point


class FogField:
    def __init__(self) -> None:
        self.tiles: dict[Point, int] = {}

    def __bool__(self) -> bool:
        return bool(self.tiles)

    def __iter__(self) -> Iterator[Point]:
        return iter(self.tiles)

    def add(self, point: Point, turns: int) -> None:
        self.tiles[point] = turns

    def clear(self) -> None:
        self.tiles.clear()

    def items(self) -> list[tuple[Point, int]]:
        return list(self.tiles.items())

    def tick(self) -> bool:
        """Count down one turn; True when the fog has just cleared completely."""
        if not self.tiles:
            return False
        for point in list(self.tiles):
            self.tiles[point] -= 1
            if self.tiles[point] <= 0:
                del self.tiles[point]
        return not self.tiles
