"""
Classes or Structs:
    MessageLog: The last fifty lines of the in-game message log.

Purpose:
    This module stores the text messages that describe each turn.
    The log is part of world state, so rewinding also rewinds its messages.
    A fixed cap keeps snapshots small.

Description:
    MessageLog wraps a list of strings and trims it to the newest fifty entries.
    Systems call add with a finished English sentence.
    The interface shows the most recent few lines in the corner of the screen.
"""

from __future__ import annotations

MAX_MESSAGES = 50


class MessageLog:
    def __init__(self) -> None:
        self.lines: list[str] = []

    def add(self, text: str) -> None:
        self.lines.append(text)
        if len(self.lines) > MAX_MESSAGES:
            del self.lines[:-MAX_MESSAGES]

    def recent(self, count: int) -> list[str]:
        return self.lines[-count:]
