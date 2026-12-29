"""
Classes or Structs:
    PracticeRoom: One room of the practice floor and the lessons taught in it.
    PracticeSpawn: One monster of the practice floor and what it does until it notices the hero.
    PracticePlan: The whole practice floor, with its hero, map, monsters, items and rooms.

Purpose:
    This module describes the handmade floor on which new players learn the game.
    The rooms, monsters and lessons are data, so changing them needs no code.
    Everything else asks the plan which room the hero is in and who lives there.

Description:
    PracticePlan is a frozen dataclass filled from practice.json by PracticePlanLoader.
    A monster's entity id is its place in the spawn list plus one, because the hero is zero.
    It is immutable, so worker threads may share it.
"""

from __future__ import annotations

from dataclasses import dataclass

from aog.content.constants import GUARDING
from aog.content.ready_hero import ReadyHero
from aog.core.types import Point


@dataclass(frozen=True, slots=True)
class PracticeRoom:
    left: int
    top: int
    right: int
    bottom: int
    lessons: tuple[str, ...]
    door: Point | None = None

    @property
    def middle(self) -> Point:
        return (self.left + self.right) // 2, (self.top + self.bottom) // 2

    def holds(self, point: Point) -> bool:
        return self.left <= point[0] <= self.right and self.top <= point[1] <= self.bottom


@dataclass(frozen=True, slots=True)
class PracticeSpawn:
    kind: str
    point: Point
    pastime: str = GUARDING
    facing: Point = (0, 0)


@dataclass(frozen=True, slots=True)
class PracticePlan:
    hero: ReadyHero
    rows: tuple[str, ...]
    rooms: tuple[PracticeRoom, ...]
    spawns: tuple[PracticeSpawn, ...]
    items: dict[Point, str]

    def room_at(self, point: Point) -> int | None:
        """The number of the room around a tile; the passages belong to none."""
        return next((i for i, room in enumerate(self.rooms) if room.holds(point)), None)

    def foes(self, room: int) -> frozenset[int]:
        """The entity ids of the monsters that start in a room."""
        area = self.rooms[room]
        return frozenset(i + 1 for i, s in enumerate(self.spawns) if area.holds(s.point))
