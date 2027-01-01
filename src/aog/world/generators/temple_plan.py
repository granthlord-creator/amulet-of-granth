"""
Classes or Structs:
    Niche: Frozen place of one god in the temple.
    TemplePlan: The ground plan of the temple as fixed positions.

Purpose:
    This module decides where everything in the Polytheistic Temple stands.
    The gods who quarrel are neighbours, so the hero always walks between them.
    The map, the rules and the pictures all read this one plan.

Description:
    Every position is an offset from the middle of the pool, so the hall is easy to redraw.
    The plan never changes between runs, because the gods don't like surprises.
    A Niche is a frozen slotted dataclass, and its statue stands right behind its altar.
"""

from __future__ import annotations

from dataclasses import dataclass

from aog.core.types import Point

WIDTH, HEIGHT = 41, 27
CENTER = (20, 12)
HALL = (12.5, 7.5)
POOL = (3.4, 2.3)
PORTAL = (0, 10)
PORCH = ((-2, 7), (2, 11))
COLUMNS = tuple((x * a, y * b) for a in (-1, 1) for b in (-1, 1) for x, y in ((7, 2), (3, 4)))
# From the lower left along the wall to the lower right.
PLACES = (
    ("hroth", (-9, 7)),
    ("hush", (-14, 1)),
    ("aldren", (-11, -5)),
    ("veshka", (-4, -8)),
    ("ulla", (4, -8)),
    ("tamsin", (11, -5)),
    ("gorrum", (14, 1)),
    ("ozmund", (9, 7)),
)


@dataclass(frozen=True, slots=True)
class Niche:
    god: str
    altar: Point

    @property
    def statue(self) -> Point:
        return self.altar[0], self.altar[1] - 1

    @property
    def keepsakes(self) -> tuple[Point, Point]:
        """What belongs to the god stands on both sides of the statue."""
        x, y = self.statue
        return (x - 2, y), (x + 2, y)


class TemplePlan:
    @staticmethod
    def at(offset: Point) -> Point:
        return CENTER[0] + offset[0], CENTER[1] + offset[1]

    @classmethod
    def niches(cls) -> tuple[Niche, ...]:
        return tuple(Niche(god, cls.at(offset)) for god, offset in PLACES)

    @classmethod
    def columns(cls) -> tuple[Point, ...]:
        return tuple(cls.at(offset) for offset in COLUMNS)

    @classmethod
    def portal(cls) -> Point:
        return cls.at(PORTAL)

    @staticmethod
    def within(x: int, y: int, reach: tuple[float, float]) -> bool:
        """Whether a tile lies in an oval around the middle."""
        return ((x - CENTER[0]) / reach[0]) ** 2 + ((y - CENTER[1]) / reach[1]) ** 2 <= 1
