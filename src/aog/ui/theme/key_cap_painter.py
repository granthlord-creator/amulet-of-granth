"""
Classes or Structs:
    KeyCapPainter: Paints a keyboard key with its label.

Purpose:
    This module shows which key does something as a small brass key.
    A drawn key is quicker to spot than a letter inside a sentence.
    The hotbar, prompts, help and menus all use the same key shape.

Description:
    KeyCapPainter draws a light cap with a darker lower edge around the label.
    The width follows the label, so Space and Enter fit as well as single letters.
    It returns the drawn width so callers can continue the line after the key.
"""

from __future__ import annotations

import pygame

from aog.input.key_bindings import KeyBindings
from aog.rendering.text_renderer import TextRenderer
from aog.ui.theme.constants import BRASS_DARK, INK, OUTLINE, PARCHMENT, PARCHMENT_DARK, UNIT
from aog.ui.theme.key_labels import KeyLabels

CAP_HEIGHT = 24
PADDING = 6


class KeyCapPainter:
    def __init__(self, text: TextRenderer) -> None:
        self._text = text
        self.bindings = KeyBindings()

    def label(self, name: str) -> str:
        """The key of a named action; any other text is printed as it is."""
        return KeyLabels.of(self.bindings.main(name)) if self.bindings.has(name) else name

    def width(self, label: str) -> int:
        return max(CAP_HEIGHT - UNIT, self._text.fonts.width(self.label(label), 22) + PADDING * 2)

    def draw(self, screen: pygame.Surface, label: str, pos: tuple[int, int]) -> int:
        width = self.width(label)
        cap = pygame.Rect(*pos, width, CAP_HEIGHT)
        pygame.draw.rect(screen, OUTLINE, cap.inflate(0, -UNIT * 2))
        pygame.draw.rect(screen, OUTLINE, cap.inflate(-UNIT * 2, 0))
        inner = cap.inflate(-UNIT * 2, -UNIT * 2)
        pygame.draw.rect(screen, BRASS_DARK, inner)
        pygame.draw.rect(screen, PARCHMENT_DARK, (inner.x, inner.y, inner.w, inner.h - UNIT))
        pygame.draw.rect(
            screen, PARCHMENT, (inner.x + UNIT, inner.y, inner.w - UNIT * 2, inner.h - UNIT * 2)
        )
        self._text.draw(
            screen, self.label(label), (cap.centerx, cap.y + 4), INK, 22, center=True, shadow=False
        )
        return width
