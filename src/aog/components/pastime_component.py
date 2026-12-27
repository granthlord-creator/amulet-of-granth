"""
Classes or Structs:
    PastimeComponent: What a monster is busy with until it notices the player.

Purpose:
    This module gives monsters a life before the fight.
    They sleep, patrol, work or argue, and each of these gives the player another way in.
    Living in a component means that rewind, peek and saves treat it like any other state.

Description:
    PastimeComponent is a mutable slotted dataclass of plain values that StateCopier can copy.
    The assigner fills it when a floor is built, and PastimeSystem moves it along every turn.
    Settle ends the pastime for good, so a monster that lost the player stays on guard.
"""

from __future__ import annotations

from dataclasses import dataclass

from aog.content.constants import GUARDING
from aog.core.types import Point


@dataclass(slots=True)
class PastimeComponent:
    kind: str = GUARDING
    facing: Point = (0, 0)
    route: tuple[Point, ...] = ()
    step: int = 0
    heading: int = 1
    waits: int = 0
    partner: int = -1
    script: int = -1
    line: int = 0
    quiet: int = 0

    def settle(self) -> None:
        """Drop everything and stand guard."""
        self.kind = GUARDING
        self.route = ()
        self.partner = self.script = -1
