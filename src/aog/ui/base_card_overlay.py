"""
Classes or Structs:
    BaseCardOverlay: Abstract row of numbered cards the player picks one from.

Purpose:
    This module gives every between-turns choice the same look and controls.
    Level-ups use it now, and perks from bosses will use it later.
    It also ignores input for a moment, so a key held in a fight does not choose by accident.

Description:
    BaseCardOverlay is a Template Method: subclasses give a title, a count and one card's content.
    It draws the frames and number keys and remembers the rectangles for CardPickMode.
    The guard time starts on the first frame drawn after new_choice was called.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import ClassVar

import pygame

from aog.rendering.constants import SCREEN_HEIGHT, SCREEN_WIDTH
from aog.ui.hud_state import HudState
from aog.ui.theme import UiTheme
from aog.ui.theme.constants import MUTED

CARD_W, CARD_H, CARD_GAP = 270, 220, 20
PADDING = 20
GUARD_MS = 400
HINT = "Click a card or press its number. Arrows and Enter work too."


class BaseCardOverlay(ABC):
    card_height: ClassVar[int] = CARD_H
    card_width: ClassVar[int] = CARD_W
    divider_y: ClassVar[int] = 120

    def __init__(self, theme: UiTheme) -> None:
        self._theme = theme
        self.cards: list[pygame.Rect] = []
        self.selected = 0
        self._shown_at: int | None = None

    @property
    def ready(self) -> bool:
        """False until the cards have been on screen long enough to be read."""
        return self._shown_at is not None and pygame.time.get_ticks() - self._shown_at >= GUARD_MS

    def new_choice(self) -> None:
        self.selected = 0
        self._shown_at = None

    def card_at(self, pos: tuple[int, int]) -> int | None:
        return next((i for i, rect in enumerate(self.cards) if rect.collidepoint(pos)), None)

    def draw(self, screen: pygame.Surface, hud: HudState) -> None:
        self.cards = []
        count = self.count(hud)
        if not count:
            return
        if self._shown_at is None:
            self._shown_at = pygame.time.get_ticks()
        width = min(self.card_width, (SCREEN_WIDTH - CARD_GAP) // count - CARD_GAP)
        middle, top = SCREEN_WIDTH // 2, (SCREEN_HEIGHT - self.card_height) // 2
        self._theme.frames.dim(screen, (6, 5, 12, 190))
        self._theme.headings.draw(screen, self.title(hud), middle, top - 96, 48)
        self._theme.text.draw(screen, HINT, (middle, top - 38), MUTED, center=True)
        left = middle - (count * width + (count - 1) * CARD_GAP) // 2
        for i in range(count):
            rect = pygame.Rect(left + i * (width + CARD_GAP), top, width, self.card_height)
            self.cards.append(rect)
            chosen = i == self.selected
            (self._theme.frames.window if chosen else self._theme.frames.quiet)(screen, rect)
            self._theme.keys.draw(screen, str(i + 1), (rect.x + PADDING, rect.y + PADDING))
            line = rect.x + PADDING, rect.y + self.divider_y
            self._theme.frames.divider(screen, *line, width - PADDING * 2)
            self.card(screen, rect, hud, i, chosen)

    @abstractmethod
    def title(self, hud: HudState) -> str:
        """Heading above the cards."""

    @abstractmethod
    def count(self, hud: HudState) -> int:
        """Number of cards; zero when there is nothing to choose."""

    @abstractmethod
    def card(
        self, screen: pygame.Surface, rect: pygame.Rect, hud: HudState, index: int, chosen: bool
    ) -> None:
        """Draw the content of one card."""
