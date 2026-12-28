"""
Classes or Structs:
    Afterimage: A copy of the Echo that fades where it struck.

Purpose:
    This module remembers the copies of a Monk that were all there at the same time.
    The rules move only one body, so the screen has to show the others by itself.
    The copies appear one after another in a blink, which looks like a storm of blows.

Description:
    Afterimage is a mutable slotted dataclass owned by the EffectStage.
    A negative age means that it hasn't appeared yet.
    AfterimageRenderer reads strength for the transparency.
"""

from __future__ import annotations

from dataclasses import dataclass

from aog.core.types import Point

AFTERIMAGE_LIFE = 0.75


@dataclass(slots=True)
class Afterimage:
    tile: Point
    target: int
    age: float = 0.0

    @property
    def strength(self) -> float:
        """From full to nothing, and nothing at all before its moment."""
        return 0.0 if self.age < 0 else max(0.0, 1.0 - self.age / AFTERIMAGE_LIFE)

    @property
    def done(self) -> bool:
        return self.age >= AFTERIMAGE_LIFE
