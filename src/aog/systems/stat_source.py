"""
Classes or Structs:
    StatSource: Frozen dataclass for one thing that adds to or takes from a number.
    StatBreakdown: Frozen dataclass with a total and every source behind it.

Purpose:
    This module describes where a character number comes from.
    Players could not tell a class bonus from a gear bonus when only totals were shown.
    Naming every source lets the interface answer that question for any number.

Description:
    Each source has a kind such as class or gear, a label for the player and an amount.
    The amounts of a breakdown always add up to its total.
    Both types are frozen, so they can be cached or passed between threads safely.
"""

from __future__ import annotations

from dataclasses import dataclass

BASE = "base"
RACE = "race"
CLASS = "class"
LEVEL = "level"
PERK = "perk"
GEAR = "gear"
MAGIC = "magic"
ATTRIBUTE = "attribute"
ORIGIN_KINDS: tuple[str, ...] = (RACE, CLASS, LEVEL, PERK, GEAR, MAGIC)


@dataclass(frozen=True, slots=True)
class StatSource:
    kind: str
    label: str
    amount: int


@dataclass(frozen=True, slots=True)
class StatBreakdown:
    total: int
    sources: tuple[StatSource, ...]

    def amount(self, kind: str) -> int:
        """Everything one kind of source adds together."""
        return sum(source.amount for source in self.sources if source.kind == kind)
