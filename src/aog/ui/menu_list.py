"""
Classes or Structs:
    MenuList: Vertical list of choices for keyboard and mouse.

Purpose:
    This module gives the title screen and the pause menu the same controls.
    Arrow keys, W and S, Enter and the mouse all work in every menu.
    The chosen line is marked by a small hourglass, so colour is not the only sign.

Description:
    The handle_event method moves the selection, clicks, and returns the option once confirmed.
    Rectangles for the mouse are remembered from the last draw.
    MenuList knows nothing about what an option does, which is left to its owner.
"""

from __future__ import annotations

import pygame

from aog.audio.interface_sounds import InterfaceSounds
from aog.input.constants import MENU_CONFIRM_KEYS
from aog.ui.theme import UiTheme
from aog.ui.theme.constants import BRASS_LIGHT, MUTED

ROW_HEIGHT = 42
MARKER_SIZE = (11, 14)
MARKER_GAP = 14
SAND_CYCLE = 6.0


class MenuList:
    def __init__(
        self, theme: UiTheme, sounds: InterfaceSounds, options: tuple[str, ...] = ()
    ) -> None:
        self._theme = theme
        self._sounds = sounds
        self.options = options
        self.selected = 0
        self._rects: list[pygame.Rect] = []

    def show(self, options: tuple[str, ...]) -> None:
        """Replace the options and start again from the first one."""
        self.options, self.selected, self._rects = options, 0, []

    def handle_event(self, event: pygame.event.Event) -> str | None:
        """Returns the option the player confirmed with this event, if any."""
        if not self.options:
            return None
        before = self.selected
        confirmed = self._confirmed(event)
        if confirmed is not None:
            self._sounds.press()
        elif self.selected != before:
            self._sounds.move()
        return confirmed

    def _confirmed(self, event: pygame.event.Event) -> str | None:
        if event.type == pygame.MOUSEMOTION or (
            event.type == pygame.MOUSEBUTTONDOWN and event.button == 1
        ):
            for i, rect in enumerate(self._rects):
                if rect.collidepoint(event.pos):
                    self.selected = i
                    if event.type == pygame.MOUSEBUTTONDOWN:
                        return self.options[i]
        elif event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_UP, pygame.K_w):
                self.selected = (self.selected - 1) % len(self.options)
            elif event.key in (pygame.K_DOWN, pygame.K_s):
                self.selected = (self.selected + 1) % len(self.options)
            elif event.key in MENU_CONFIRM_KEYS:
                return self.options[self.selected]
        return None

    def draw(self, screen: pygame.Surface, center_x: int, y: int, clock: float) -> None:
        text = self._theme.text
        self._rects = []
        for i, option in enumerate(self.options):
            chosen = i == self.selected
            width = text.fonts.width(option, 34)
            row = pygame.Rect(center_x - width // 2 - 50, y + i * ROW_HEIGHT, width + 100, 40)
            self._rects.append(row)
            color = BRASS_LIGHT if chosen else MUTED
            text.draw(screen, option, (center_x, row.y + 9), color, 34, center=True)
            if chosen:
                # The sand runs down and then back up, so the loop has no jump.
                fill = abs(1 - clock % SAND_CYCLE / SAND_CYCLE * 2)
                glass = self._theme.hourglass.glass(*MARKER_SIZE, fill, int(clock * 12))
                left = center_x - width // 2 - MARKER_GAP - glass.get_width()
                screen.blit(glass, (left, row.y + 4))
                screen.blit(glass, (center_x + width // 2 + MARKER_GAP, row.y + 4))
