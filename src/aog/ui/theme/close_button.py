"""
Classes or Structs:
    CloseButton: The X on the corner of every window that can be closed.

Purpose:
    This module lets players who use the mouse close windows without the keyboard.
    Every window shows the same X in the same place.
    Clicking it does exactly what Esc does, so each window keeps its own rules.

Description:
    CloseButton holds only static methods, because its place follows from the window.
    Views call draw after painting their frame.
    Input code calls as_escape, an Adapter that turns a click on the X into an Esc key press.
"""
from __future__ import annotations

import pygame

from aog.ui.theme.constants import BRASS, BRASS_LIGHT, GLASS, GLASS_LIFT, LOSS, OUTLINE, UNIT

SIZE = 28
OUTWARD = 8
ARM = 5


class CloseButton:
    @staticmethod
    def rect(window: pygame.Rect) -> pygame.Rect:
        """The button sits on the top right corner, reaching a little over the frame."""
        return pygame.Rect(window.right + OUTWARD - SIZE, window.y - OUTWARD, SIZE, SIZE)

    @classmethod
    def draw(cls, screen: pygame.Surface, window: pygame.Rect) -> None:
        rect = cls.rect(window)
        hover = pygame.display.get_init() and rect.collidepoint(pygame.mouse.get_pos())
        pygame.draw.rect(screen, OUTLINE, rect)
        pygame.draw.rect(screen, BRASS_LIGHT if hover else BRASS, rect.inflate(-2, -2), UNIT)
        pygame.draw.rect(screen, GLASS_LIFT if hover else GLASS, rect.inflate(-6, -6))
        color = LOSS if hover else BRASS_LIGHT
        for step in range(-ARM, ARM + 1, UNIT):
            for side in (step, -step):
                screen.fill(color, (rect.centerx + step - 1, rect.centery + side - 1, UNIT, UNIT))

    @classmethod
    def as_escape(cls, event: pygame.event.Event, window: pygame.Rect | None) -> pygame.event.Event:
        """A left click on the X becomes Esc; every other event stays what it was."""
        if window is None or event.type != pygame.MOUSEBUTTONDOWN or event.button != 1:
            return event
        if not cls.rect(window).collidepoint(event.pos):
            return event
        return pygame.event.Event(pygame.KEYDOWN, key=pygame.K_ESCAPE, mod=0, unicode="")
