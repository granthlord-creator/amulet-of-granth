"""
Classes or Structs:
    Flight: A missile picture on its way from one point to another.

Purpose:
    The rules often move a missile to its goal within a single action.
    Without help the player would only see it hit, never fly.
    A flight replays that journey in a blink before the impact is shown.

Description:
    Flight is a mutable slotted dataclass owned by the EffectStage.
    Position runs in a straight line, and lift adds the arc of a thrown bomb.
    A piercing missile stretches its flight with every creature it passes.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

from aog.core.types import Point
from aog.effects.vfx.effect_track import EffectTrack

Spot = tuple[float, float]


@dataclass(slots=True)
class Flight:
    tracks: tuple[EffectTrack, ...]
    start: Spot
    end: Spot
    span: float
    lift: float = 0.0
    age: float = 0.0
    item: str = ""
    spot: Point | None = None

    @property
    def done(self) -> bool:
        return self.age >= self.span

    @property
    def angle(self) -> float:
        return math.atan2(self.end[1] - self.start[1], self.end[0] - self.start[0])

    @property
    def position(self) -> Spot:
        share = min(1.0, self.age / self.span) if self.span else 1.0
        x = self.start[0] + (self.end[0] - self.start[0]) * share
        y = self.start[1] + (self.end[1] - self.start[1]) * share
        return x, y - math.sin(share * math.pi) * self.lift
