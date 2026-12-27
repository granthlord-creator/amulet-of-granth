"""
Classes or Structs:
    ReadingText: The size of everything the player reads in sentences.

Purpose:
    This module makes descriptions and messages larger for players who want it.
    Numbers and labels on fixed panels keep their size, because their space is fixed.
    One object decides for every tooltip, message, name tag and floating text.

Description:
    ReadingText is a small mutable value that the settings change while the game runs.
    The pixel letters only look sharp in whole steps, so grow picks the next step up.
    Widgets ask it for a size and a line height every time they draw.
"""

from __future__ import annotations

from dataclasses import dataclass

BODY_SIZE = 22
BODY_LINE = 22
STEP = 10


@dataclass(slots=True)
class ReadingText:
    large: bool = False

    def grow(self, size: int) -> int:
        return size + STEP if self.large else size

    @property
    def size(self) -> int:
        return self.grow(BODY_SIZE)

    @property
    def line_height(self) -> int:
        return self.grow(BODY_LINE)
