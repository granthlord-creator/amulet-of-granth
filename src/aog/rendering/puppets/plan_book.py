"""
Classes or Structs:
    BodyPlan: The body and the cuts of one kind of monster.
    PlanBook: All body plans, read from the data file.

Purpose:
    Which monster has which body, and where its picture is cut, is data and not code.
    A monster without a plan, such as a heap of bones, simply stays a still picture.
    The combat observer also asks here how long a blow takes to land.

Description:
    PlanBook is a Flyweight that is read once and shared through the shared method.
    Boxes are given as left, top, right and bottom pixels inside the monster's cell, all
    included.
    A pivot is the pixel that a part turns around.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from functools import cache
from pathlib import Path

from aog.rendering.puppets.bodies import BODIES, BaseBody
from aog.rendering.puppets.constants import LEAD
from aog.rendering.puppets.part_cutter import Cut, read_cuts

PLAN_FILE = Path(__file__).resolve().parents[2] / "data" / "art" / "puppets.json"


@dataclass(frozen=True, slots=True)
class BodyPlan:
    body: BaseBody
    cuts: tuple[Cut, ...]


class PlanBook:
    def __init__(self, path: Path = PLAN_FILE) -> None:
        entries = json.loads(path.read_text(encoding="utf-8"))
        self._plans = {
            kind: BodyPlan(BODIES[entry["body"]], read_cuts(entry.get("parts", {})))
            for kind, entry in entries.items()
        }

    @staticmethod
    @cache
    def shared() -> PlanBook:
        return PlanBook()

    @property
    def kinds(self) -> tuple[str, ...]:
        return tuple(self._plans)

    def of(self, kind: str) -> BodyPlan | None:
        return self._plans.get(kind)

    def lead(self, kind: str) -> float:
        """Seconds from the start of a monster's swing to the moment it lands."""
        plan = self._plans.get(kind)
        return LEAD if plan is None else plan.body.lead
