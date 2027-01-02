"""
Classes or Structs:
    TraitPairs: Frozen table of the gear traits that help each other.

Purpose:
    This module knows which traits make a build when they are worn together.
    One trait usually sets something up and its partner rewards it.
    Champions use the table to drop gear that fits what the hero wears.

Description:
    TraitPairs is a frozen Flyweight that maps each trait to all of its partners.
    It is built once from records with two sides, and every trait of one side fits the other side.
    Names that no trait has raise an error, so a spelling mistake stops the game at once.
"""

from __future__ import annotations

from collections.abc import Collection, Iterable, Mapping
from dataclasses import dataclass, field

NOBODY: frozenset[str] = frozenset()


@dataclass(frozen=True, slots=True)
class TraitPairs:
    partners: Mapping[str, frozenset[str]] = field(default_factory=dict)

    @classmethod
    def build(
        cls, records: Iterable[Mapping[str, list[str]]], known: Collection[str]
    ) -> TraitPairs:
        found: dict[str, set[str]] = {}
        for record in records:
            for one in record["one"]:
                for other in record["other"]:
                    if one != other:
                        found.setdefault(one, set()).add(other)
                        found.setdefault(other, set()).add(one)
        unknown = set(found) - set(known)
        if unknown:
            raise ValueError(f"unknown traits in trait pairs: {sorted(unknown)}")
        return cls({trait: frozenset(others) for trait, others in found.items()})

    def of(self, trait: str) -> frozenset[str]:
        """Every trait that fits this one; empty for a trait that stands alone."""
        return self.partners.get(trait, NOBODY)
