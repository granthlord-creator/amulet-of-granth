"""
Classes or Structs:
    NameField: Text box in which the player types the name of their hero.

Purpose:
    This module lets a hero be more than a race and a class.
    A name makes a run easier to remember and a loss easier to mourn.
    It is optional, so nobody has to think of one before playing.

Description:
    NameField keeps what was typed and takes only signs that the pixel font can show.
    Accented letters turn into their plain form, because the font has no accents.
    The CharacterSelectState sends it text and backspaces and decides when it is active.
"""

from __future__ import annotations

import unicodedata

import pygame

from aog.ui.theme import UiTheme
from aog.ui.theme.constants import BODY, BRASS_LIGHT, GLASS_EDGE, MUTED

MAX_NAME = 14
SIGNS = " '-."
PLAIN = str.maketrans(
    {"ı": "i", "ø": "o", "Ø": "O", "ł": "l", "Ł": "L", "ß": "ss", "’": "'"}
)
PLACEHOLDER = "Name your hero"
BLINK = 1.0


class NameField:
    def __init__(self, theme: UiTheme) -> None:
        self._theme = theme
        self._typed = ""

    @property
    def name(self) -> str:
        return self._typed.strip()

    def type(self, text: str) -> None:
        """Add letters, without doubled spaces and only as many as fit."""
        for sign in unicodedata.normalize("NFKD", text.translate(PLAIN)):
            allowed = sign.isascii() and (sign.isalnum() or sign in SIGNS)
            doubled = sign == " " and (not self._typed or self._typed.endswith(" "))
            if allowed and not doubled and len(self._typed) < MAX_NAME:
                self._typed += sign

    def erase(self) -> None:
        self._typed = self._typed[:-1]

    def draw(self, screen: pygame.Surface, rect: pygame.Rect, active: bool, clock: float) -> None:
        theme, hovered = self._theme, bool(rect.collidepoint(pygame.mouse.get_pos()))
        theme.frames.slot(screen, rect, BRASS_LIGHT if active else GLASS_EDGE, active or hovered)
        x, y = rect.x + 14, rect.y + 12
        if self._typed:
            x += theme.text.draw(screen, self._typed, (x, y), BRASS_LIGHT if active else BODY) + 3
        elif not active:
            theme.text.draw(screen, PLACEHOLDER, (x, y), MUTED)
        if active and clock % BLINK < BLINK / 2:
            screen.fill(BRASS_LIGHT, (x, rect.y + 10, 2, rect.h - 20))
