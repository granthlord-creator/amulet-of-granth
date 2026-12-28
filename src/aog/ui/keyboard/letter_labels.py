"""
Classes or Structs:
    LetterLabels: Gives every entry of a list its own letter.

Purpose:
    This module lets the player choose an entry with a single key.
    Entries after the last letter have none and are reached with the arrow keys.
    The key that closes the window never becomes a letter, so it always closes.

Description:
    LetterLabels counts through the alphabet and leaves out the keys it is told to skip.
    The label method names an entry, and the index method reads a key press back.
    Letters belong to places and not to things, so they never jump around.
"""

from __future__ import annotations

from collections.abc import Collection
from string import ascii_lowercase

import pygame


class LetterLabels:
    def __init__(self, skip: Collection[int] = ()) -> None:
        self._labels = tuple(letter for letter in ascii_lowercase if ord(letter) not in skip)

    def label(self, index: int) -> str:
        return self._labels[index] if 0 <= index < len(self._labels) else ""

    def index(self, event: pygame.event.Event) -> int | None:
        """The entry a key press asks for."""
        if not 0 < event.key < 128:
            return None
        letter = chr(event.key)
        return self._labels.index(letter) if letter in self._labels else None
