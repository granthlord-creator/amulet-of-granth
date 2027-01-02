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
from aog.rendering.puppets import Motion, Performance


@dataclass(slots=True)
class FallenFigure:
    kind: str
    x: float
    y: float
    wait: float
    age: float = 0.0
    goal: tuple[float, float] | None = None
    glide: float = 0.0
    span: float = FALLEN_TIME
    act: Performance | None = None

    @property
    def spot(self) -> tuple[float, float]:
        """Where the figure is now; some are drawn to a goal before they fade."""
        if self.goal is None or not self.glide:
            return self.x, self.y
        share = max(0.0, min(1.0, (self.age - self.wait) / self.glide))
        share *= share
        gx, gy = self.goal
        return self.x + (gx - self.x) * share, self.y + (gy - self.y) * share

    def topple(self) -> None:
        """A moving figure falls over first and lies there for a moment before it fades."""
        if self.act is None:
            return
        since = self.age - self.wait
        if since >= 0 and self.act.motion is not Motion.FALL:
            self.act.start(Motion.FALL)
        if since >= 0:
            self.act.age = since

    @property
    def progress(self) -> float:
        return max(0.0, min(1.0, (self.age - self.wait - self.glide) / self.span))

    @property
    def done(self) -> bool:
        return self.age >= self.wait + self.glide + self.span
