"""
Classes or Structs:
    Wound: Frozen note about one time the hero lost health.

Purpose:
    This module describes a hit so that it can still be explained after the hero has died.
    The death screen shows what hit, with which damage, how hard, and what was left.
    Names are stored as text, because the attacker may be gone by then.

Description:
    Wound is a frozen slotted dataclass, and its deepcopy hook lets world snapshots share it.
    The sprite is the monster kind of the attacker, or empty when no monster was involved.
    A tick is damage from something that lingers, such as poison, and count says how many ticks
    were added up.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True, slots=True)
class Wound:
    turn: int
    source: str
    cause: str
    kind: str
    amount: int
    before: int
    crit: bool = False
    tick: bool = False
    sprite: str = ""
    count: int = 1

    def __deepcopy__(self, memo: dict[int, Any]) -> Wound:
        return self

    @property
    def left(self) -> int:
        """The health that was left afterwards."""
        return max(0, self.before - self.amount)
