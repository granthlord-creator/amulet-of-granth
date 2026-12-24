"""
Classes or Structs:
    PositionComponent: Grid position of an entity on the current floor.

Purpose:
    This module stores where an entity stands.
    Movement, sight, combat range and rendering all need the same coordinates.
    Keeping position separate lets systems move entities without touching other data.

Description:
    PositionComponent is a mutable slotted dataclass with x and y.
    The point property returns the position as a tuple for dictionary lookups.
    The distance_to method gives the Chebyshev distance used for eight-way movement.
"""

from __future__ import annotations

from dataclasses import dataclass

from aog.core.types import Point


@dataclass(slots=True)
class PositionComponent:
    x: int
    y: int

    @property
    def point(self) -> Point:
        return self.x, self.y

    def move_to(self, x: int, y: int) -> None:
        self.x, self.y = x, y

    def distance_to(self, other: PositionComponent) -> int:
        return max(abs(self.x - other.x), abs(self.y - other.y))
