"""
Classes or Structs:
    SpellTomeTable: Decides whether a find is a spell tome, and of which rarity.

Purpose:
    This module makes strong spells scarce without ever ruling them out.
    A great spell on an early floor should be the story of that run.
    Tier 2 grows with depth, while the best spells stay equally unlikely on every floor for now.

Description:
    SpellTomeTable sorts the tomes into tier 1, tier 2, tier 3 and two-school spells.
    Each floor lists one percentage per group, and all spells of a group are equally likely.
    Every roll takes an explicit random stream, which keeps generation deterministic.
"""

from __future__ import annotations

import random

from aog.content.content_registry import ContentRegistry

GROUPS = 4
DUO_GROUP = 3


class SpellTomeTable:
    def __init__(self, content: ContentRegistry) -> None:
        self._content = content
        groups: list[list[str]] = [[] for _ in range(GROUPS)]
        for item in content.items.values():
            if item.teaches:
                groups[self.group(item.teaches)].append(item.key)
        self._groups = tuple(tuple(group) for group in groups)

    def group(self, spell_key: str) -> int:
        """Which of the floor's percentages a spell belongs to."""
        template = self._content.spells[spell_key]
        return DUO_GROUP if template.is_duo else template.tier - 1

    def roll(self, floor: int, rng: random.Random) -> str | None:
        """The key of a tome, or None when the find is a potion or a scroll."""
        ticket = rng.random() * 100
        for chance, tomes in zip(self._content.floors[floor - 1].spell_odds, self._groups):
            if ticket < chance and tomes:
                return rng.choice(tomes)
            ticket -= chance
        return None
