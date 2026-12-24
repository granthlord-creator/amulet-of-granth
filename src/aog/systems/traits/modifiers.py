"""
Classes or Structs:
    Modifiers: Frozen, summed table of every numeric modifier a character has.

Purpose:
    This module gives rules one simple question to ask: how much of this modifier do I have.
    Race, class, perks and mutations all add into the same table, so combinations stack.
    Missing modifiers read as zero, so rules never need to check whether a key exists.

Description:
    Modifiers is a frozen slotted dataclass wrapping a read-only mapping of key to integer.
    The get method returns zero for absent keys and has returns whether a key is above zero.
    The sum_of class method adds any number of source tables together.
"""

from __future__ import annotations

from collections.abc import Iterable, Mapping
from dataclasses import dataclass, field
from types import MappingProxyType


@dataclass(frozen=True, slots=True)
class Modifiers:
    values: Mapping[str, int] = field(default_factory=lambda: MappingProxyType({}))

    @classmethod
    def sum_of(cls, sources: Iterable[Mapping[str, int]]) -> Modifiers:
        total: dict[str, int] = {}
        for source in sources:
            for key, value in source.items():
                total[key] = total.get(key, 0) + value
        return cls(MappingProxyType(total))

    def get(self, key: str) -> int:
        return self.values.get(key, 0)

    def has(self, key: str) -> bool:
        return self.get(key) > 0

    def pct(self, key: str, base: int = 100) -> float:
        """The factor base+value percent, never below zero, e.g. 150 percent gives 1.5."""
        return max(0, base + self.get(key)) / 100
