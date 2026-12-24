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
    The interrupt method breaks a call that has started, and stuns, freezing and fear use it.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(slots=True)
class BrainComponent:
    backed_off: bool = False
    retreats: int = 0
    fled: bool = False
    flee_turns: int = 0
    called: bool = False
    calling_since: int | None = None

    @property
    def is_calling(self) -> bool:
        return self.calling_since is not None

    def interrupt(self) -> None:
        """Break a call that has started; the monster does not get to try again."""
        if self.is_calling:
            self.calling_since = None
            self.called = True
