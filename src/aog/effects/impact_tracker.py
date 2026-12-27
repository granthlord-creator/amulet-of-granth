"""
Classes or Structs:
    ImpactTracker: Screen-wide feelings of impact such as shake, hit-stop and the hurt flash.

Purpose:
    This module makes hits feel heavy.
    Screen shake, a tiny freeze on impact and a red vignette when you are hurt all decay over time.
    The rewind effect is timed here too.

Description:
    ImpactTracker stores four decaying timers and offers small methods to bump them.
    The shake_offset method turns the shake trauma into a random pixel offset.
    It uses its own cosmetic random generator, never the simulation's.
"""

from __future__ import annotations

import random

from aog.effects.constants import REWIND_FX_TIME, SHAKE_DECAY

SHAKE_PIXELS = 14


class ImpactTracker:
    def __init__(self, rng: random.Random) -> None:
        self._rng = rng
        self.shake = 0.0
        self.hitstop = 0.0
        self.hurt = 0.0
        self.rewind_fx = 0.0

    def add_shake(self, amount: float) -> None:
        self.shake = min(1.0, self.shake + amount)

    def at_least_shake(self, amount: float) -> None:
        self.shake = max(self.shake, amount)

    def freeze(self, seconds: float) -> None:
        self.hitstop = max(self.hitstop, seconds)

    def start_rewind(self) -> None:
        self.rewind_fx = REWIND_FX_TIME

    def reset(self) -> None:
        self.shake = self.hitstop = self.hurt = self.rewind_fx = 0.0

    def update(self, dt: float) -> None:
        self.shake = max(0.0, self.shake - dt * SHAKE_DECAY)
        self.hurt = max(0.0, self.hurt - dt)
        self.rewind_fx = max(0.0, self.rewind_fx - dt)

    def consume_hitstop(self, dt: float) -> bool:
        """True while the game is frozen on an impact."""
        if self.hitstop > 0:
            self.hitstop -= dt
            return True
        return False

    def shake_offset(self) -> tuple[float, float]:
        trauma = self.shake * self.shake
        return (
            self._rng.uniform(-1, 1) * SHAKE_PIXELS * trauma,
            self._rng.uniform(-1, 1) * SHAKE_PIXELS * trauma,
        )
