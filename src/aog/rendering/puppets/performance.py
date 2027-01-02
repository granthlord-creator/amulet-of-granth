"""
Classes or Structs:
    Performance: What one figure is being seen doing, and for how long.

Purpose:
    The picture of a figure depends on what it did last and how far it has walked.
    This module keeps that, so that the rules of the game never have to know.
    A new motion always cuts an old one short, because the player must never wait for one.

Description:
    Performance is a mutable slotted dataclass owned by an EntityVisual on the main thread.
    A blow does not interrupt a figure that has just begun to act, or its own attack would never
    be seen.
    Falling is the last motion, and only rise ends it.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

from aog.rendering.puppets.constants import BUSY_TIME, GAIT_LIMIT
from aog.rendering.puppets.motion import Motion

WALK_GRACE = 0.07
STILL = 0.004
QUIET = (Motion.STAND, Motion.HURT)


@dataclass(slots=True)
class Performance:
    motion: Motion = Motion.STAND
    age: float = 0.0
    facing: int = 1
    stride: float = 0.0
    walking: float = 0.0
    _ahead: float = 0.0

    def start(self, motion: Motion, toward: float = 0.0) -> None:
        """Begin a motion; toward is how far to the right its goal is."""
        if self.motion is Motion.FALL:
            return
        if motion is Motion.STRIKE and self.just_began:
            return
        busy = self.motion not in QUIET and self.age < BUSY_TIME
        if motion is Motion.HURT and busy:
            return
        self.motion, self.age = motion, 0.0
        self.face(toward)

    @property
    def just_began(self) -> bool:
        """An ability has its own move, which the blows that belong to it don't replace."""
        return self.motion not in QUIET and self.age == 0.0

    def face(self, toward: float) -> None:
        if toward and self.motion is not Motion.FALL:
            self.facing = 1 if toward > 0 else -1

    def rise(self) -> None:
        if self.motion is Motion.FALL:
            self.motion, self.age = Motion.STAND, 0.0

    def aim(self, drawn: bool) -> None:
        """Keep the string pulled for as long as an arrow waits on it, and then let go."""
        if not drawn:
            if self.motion is Motion.AIM:
                self.motion, self.age = Motion.LOOSE, 0.0
        elif self.motion not in (Motion.AIM, Motion.FALL):
            if self.motion is Motion.STAND or self.age >= BUSY_TIME:
                self.motion, self.age = Motion.AIM, 0.0

    def travel(self, dx: float, dy: float) -> None:
        """The figure was moved by a part of a tile."""
        step = math.hypot(dx, dy)
        if step < STILL:
            return
        self._ahead += step
        self.walking = WALK_GRACE
        if abs(dx) * 2 > abs(dy):
            self.face(dx)

    def advance(self, dt: float) -> None:
        self.age += dt
        self.stride += min(self._ahead, dt * GAIT_LIMIT)
        self._ahead = 0.0
        self.walking = max(0.0, self.walking - dt)
