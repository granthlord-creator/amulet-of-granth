"""
Classes or Structs:
    SpellbookComponent: The spells a character knows and the ones placed on the hotbar.

Purpose:
    This module stores which spells the player has learned.
    Only memorized spells appear on the hotbar, so a large spellbook stays manageable.
    Tomes, class choices and the debug arena all add spells through this one place.

Description:
    SpellbookComponent is a mutable slotted dataclass with two ordered lists of spell keys.
    The learn method adds a spell and memorizes it while hotbar room remains.
    SpellRegistry reads it to decide which spells the player may cast.
"""

from __future__ import annotations

from dataclasses import dataclass, field

MAX_MEMORIZED = 8


@dataclass(slots=True)
class SpellbookComponent:
    known: list[str] = field(default_factory=list)
    memorized: list[str] = field(default_factory=list)

    def knows(self, key: str) -> bool:
        return key in self.known

    def learn(self, key: str) -> bool:
        """Add a spell; True when it was new. New spells go on the hotbar while there is room."""
        if key in self.known:
            return False
        self.known.append(key)
        if len(self.memorized) < MAX_MEMORIZED:
            self.memorized.append(key)
        return True

    def toggle_memorized(self, key: str) -> bool:
        """Put a known spell on the hotbar or take it off; False when the hotbar is full."""
        if key in self.memorized:
            self.memorized.remove(key)
            return True
        if key not in self.known or len(self.memorized) >= MAX_MEMORIZED:
            return False
        self.memorized.append(key)
        return True
