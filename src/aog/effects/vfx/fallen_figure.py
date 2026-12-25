"""
Classes or Structs:
    FallenFigure: The last moment of a slain monster.

Purpose:
    The rules remove a monster at once, often before the missile that killed it is seen.
    This record keeps its picture standing until the blow lands.
    Then the figure crumbles instead of blinking out.

Description:
    FallenFigure is a mutable slotted dataclass owned by the EffectStage.
    Wait is the time until the blow arrives, and age counts up through it.
    Progress runs from zero to one while the figure crumbles.
"""

from __future__ import annotations

from dataclasses import dataclass

from aog.effects.vfx.constants import FALLEN_TIME


@dataclass(slots=True)
class FallenFigure:
    kind: str
    x: float
    y: float
    wait: float
    age: float = 0.0

    @property
    def progress(self) -> float:
        return max(0.0, min(1.0, (self.age - self.wait) / FALLEN_TIME))

    @property
    def done(self) -> bool:
        return self.age >= self.wait + FALLEN_TIME
