"""
Classes or Structs:
    PracticePlanLoader: Reads the practice floor from its JSON file.

Purpose:
    This module turns the drawn map of the practice floor into a PracticePlan.
    A map drawn with letters is easy to read and to change.
    Only the practice floor needs this file, so normal runs never load it.

Description:
    PracticePlanLoader is a Factory that looks every letter of the map up in the file's tables.
    Monsters are listed row by row, which fixes their entity ids.
    The hero has the same form as the ready heroes and is read by ReadyHeroLoader.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from aog.content.constants import GUARDING
from aog.content.practice_plan import PracticePlan, PracticeRoom, PracticeSpawn
from aog.core.types import Point
from aog.factories.content_loader import DEFAULT_DATA_DIR
from aog.factories.ready_hero_loader import ReadyHeroLoader

FILE_NAME = "practice.json"


class PracticePlanLoader:
    def __init__(self, data_dir: Path = DEFAULT_DATA_DIR) -> None:
        self._data_dir = data_dir

    def load(self) -> PracticePlan:
        data = json.loads((self._data_dir / FILE_NAME).read_text(encoding="utf-8"))
        rows = tuple(data["rows"])
        marks = [((x, y), mark) for y, row in enumerate(rows) for x, mark in enumerate(row)]
        monsters, items = data["monsters"], data["items"]
        return PracticePlan(
            hero=ReadyHeroLoader.read(data["hero"]),
            rows=rows,
            rooms=tuple(self._room(record) for record in data["rooms"]),
            spawns=tuple(self._spawn(monsters[m], p) for p, m in marks if m in monsters),
            items={point: items[mark] for point, mark in marks if mark in items},
        )

    @staticmethod
    def _room(record: dict[str, Any]) -> PracticeRoom:
        door = record["door"]
        return PracticeRoom(
            *record["area"], tuple(record["lessons"]), (door[0], door[1]) if door else None
        )

    @staticmethod
    def _spawn(record: dict[str, Any], point: Point) -> PracticeSpawn:
        dx, dy = record.get("facing", (0, 0))
        return PracticeSpawn(record["kind"], point, record.get("pastime", GUARDING), (dx, dy))
