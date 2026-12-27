"""
Classes or Structs:
    PlacedScene: Frozen note of where a scene stands on a floor.

Purpose:
    This module remembers which hand-made rooms a floor holds.
    The map is carved long before the monsters and the loot arrive.
    Both steps must read the same cells, also when the room was mirrored.

Description:
    PlacedScene is a frozen slotted dataclass that joins a SceneTemplate with a corner tile.
    Its cells method walks over every tile of the room together with its letter.
    It never changes after generation, so world snapshots can share it.
"""

from __future__ import annotations

from collections.abc import Iterator
from dataclasses import dataclass

from aog.content.scene_template import DOOR, SceneTemplate
from aog.core.types import Point


@dataclass(frozen=True, slots=True)
class PlacedScene:
    template: SceneTemplate
    left: int
    top: int
    mirrored: bool = False

    @property
    def rows(self) -> tuple[str, ...]:
        rows = self.template.rows
        return tuple(row[::-1] for row in rows) if self.mirrored else rows

    @property
    def area(self) -> tuple[slice, slice]:
        """The whole box of the room, walls included, as a pair of array slices."""
        width, height = self.template.width, self.template.height
        return slice(self.left, self.left + width), slice(self.top, self.top + height)

    @property
    def centre(self) -> tuple[float, float]:
        template = self.template
        return self.left + (template.width - 1) / 2, self.top + (template.height - 1) / 2

    @property
    def door(self) -> Point:
        return next(point for point, cell in self.cells() if cell == DOOR)

    @property
    def outside(self) -> Point:
        """The tile in front of the door."""
        x, y = self.door
        if x == self.left:
            return x - 1, y
        if x == self.left + self.template.width - 1:
            return x + 1, y
        return x, y + (1 if y > self.top else -1)

    def cells(self) -> Iterator[tuple[Point, str]]:
        for j, row in enumerate(self.rows):
            for i, cell in enumerate(row):
                yield (self.left + i, self.top + j), cell
