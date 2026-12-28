"""
Classes or Structs:
    BrainComponent: What a monster's behaviours need to remember between turns.

Purpose:
    This module gives monsters a small memory, so a behaviour can last longer than one action.
    A coward remembers that it already ran, and a caller remembers that it is drawing breath.
    Living in a component means that rewind, peek and saves treat it like any other state.

Description:
    BrainComponent is a mutable slotted dataclass of plain values that StateCopier can copy.
    Each Strategy in aog.ai.behaviours reads and writes only its own fields.
    Interrupt breaks a call for good but a drum only for now, and settle drops every plan.
"""

from __future__ import annotations

from dataclasses import dataclass

from aog.core.types import Point


@dataclass(slots=True)
class BrainComponent:
    backed_off: bool = False
    retreats: int = 0
    pressed: int = 0
    fled: bool = False
    flee_turns: int = 0
    called: bool = False
    calling_since: int | None = None
    drumming: bool = False
    ringing: bool = False
    facing: Point = (0, 0)
    flanked: int = 0
    provoked: bool = False
    enraged: bool = False
    flutter: int = 0
    last_health: int = 0
    fallen_kind: str = ""
    twin: int = 0
    meals: int = 0

    @property
    def is_calling(self) -> bool:
        return self.calling_since is not None

    def interrupt(self) -> None:
        """Break a call that has started; the monster does not get to try again."""
        self.drumming = self.ringing = False
        if self.is_calling:
            self.calling_since = None
            self.called = True

    def settle(self) -> None:
        """Drop what was under way when the player disappears, so it starts afresh next time."""
        self.calling_since = None
        self.flee_turns = 0
        self.pressed = 0
        self.drumming = self.ringing = False
