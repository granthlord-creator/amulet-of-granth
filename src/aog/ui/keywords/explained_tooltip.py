"""
Classes or Structs:
    ExplainedTooltip: Tooltip that explains special words when the mouse rests on something.

Purpose:
    This module offers help exactly where a new word appears.
    A quick glance shows the normal tooltip only, so experienced players are not slowed down.
    Resting the mouse for a moment opens a second box with the meanings.

Description:
    ExplainedTooltip extends Tooltip and adds the box to every draw call (Decorator idea).
    It keeps the time since the same words are shown and forgets it after a short pause.
    The second box goes beside the first one, away from the mouse, or above or below it.
"""

from __future__ import annotations

from collections.abc import Callable

import pygame

from aog.rendering.constants import SCREEN_HEIGHT, SCREEN_WIDTH
from aog.ui.keywords.constants import FORGET_MS, LINGER_MS, WORD_WIDTH
from aog.ui.keywords.keyword_glossary import KeywordGlossary
from aog.ui.theme import UiTheme
from aog.ui.tooltip import SCREEN_GAP, Line, Tooltip

SIDE_GAP = 4


class ExplainedTooltip(Tooltip):
    def __init__(
        self, theme: UiTheme, clock: Callable[[], int] = pygame.time.get_ticks
    ) -> None:
        super().__init__(theme)
        self._clock = clock
        self._side = Tooltip(theme, WORD_WIDTH)
        self._words: tuple[str, ...] = ()
        self._since = self._seen = 0

    def draw(self, screen: pygame.Surface, lines: list[Line], pos: tuple[int, int]) -> pygame.Rect:
        box = super().draw(screen, lines, pos)
        self.explain(screen, box, lines)
        return box

    def explain(self, screen: pygame.Surface, box: pygame.Rect, lines: list[Line]) -> None:
        """Open the explanation beside a box once the mouse has rested long enough."""
        words, now = KeywordGlossary.find(lines), self._clock()
        if words != self._words or now - self._seen > FORGET_MS:
            self._since = now
        self._words, self._seen = words, now
        if words and now - self._since >= LINGER_MS:
            help_lines = KeywordGlossary.lines(words)
            place = self.place(box, self._side.size(help_lines))
            self._side.draw(screen, help_lines, place)

    @staticmethod
    def place(box: pygame.Rect, size: tuple[int, int]) -> tuple[int, int]:
        """The corner of a second box that stays on the screen and off the first one."""
        right = (box.right + SIDE_GAP, box.y)
        left = (box.x - SIDE_GAP - size[0], box.y)
        sides = [left, right] if pygame.mouse.get_pos()[0] >= box.right else [right, left]
        sides += [(box.x, box.bottom + SIDE_GAP), (box.x, box.y - SIDE_GAP - size[1])]
        for x, y in sides:
            beside = y == box.y
            fits_across = x >= SCREEN_GAP and x + size[0] <= SCREEN_WIDTH - SCREEN_GAP
            fits_down = y >= SCREEN_GAP and y + size[1] <= SCREEN_HEIGHT - SCREEN_GAP
            if fits_across and (beside or fits_down):
                return x, y
        return sides[0]
