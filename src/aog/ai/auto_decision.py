"""
Classes or Structs:
    AutoDecision: Frozen answer of an autopilot strategy, either a step or a reason to stop.

Purpose:
    This module gives the autopilot strategies one shared result type.
    A step is a direction the player should move one tile in.
    A stop carries the reason so the interface can explain why it stopped.

Description:
    AutoDecision is a frozen slotted dataclass, safe to pass between threads.
    The step class method and the stop class method build the two kinds of answer.
    The caller turns a step into a normal MoveCommand, so the choice stays replayable.
"""

from __future__ import annotations

from dataclasses import dataclass

from aog.core.types import Point


@dataclass(frozen=True, slots=True)
class AutoDecision:
    direction: Point | None = None
    stop_reason: str = ""

    @classmethod
    def step(cls, dx: int, dy: int) -> AutoDecision:
        return cls(direction=(dx, dy))

    @classmethod
    def stop(cls, reason: str) -> AutoDecision:
        return cls(stop_reason=reason)

    @property
    def is_stop(self) -> bool:
        return self.direction is None
