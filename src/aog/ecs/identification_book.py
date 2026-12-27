"""
Classes or Structs:
    IdentificationBook: Which scroll and potion kinds are known and how each one looks this run.

Purpose:
    This module stores the run's identification state.
    Scrolls and potions look different every run until you use or identify them.
    Keeping it in world state means rewinding also forgets what you learned in that turn.

Description:
    IdentificationBook holds a set of known item keys and a dictionary of appearance indexes.
    The appearance index picks a potion look, or for scrolls a seal colour plus label seed.
    AppearanceShuffler fills it once from its own seeded random stream.
"""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(slots=True)
class IdentificationBook:
    known: set[str] = field(default_factory=set)
    appearance: dict[str, int] = field(default_factory=dict)

    def learn(self, base_key: str) -> None:
        self.known.add(base_key)

    def knows(self, base_key: str) -> bool:
        return base_key in self.known
