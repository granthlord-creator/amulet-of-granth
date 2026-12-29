"""
Classes or Structs:
    PracticeOffer: Window that offers the practice floor before the first run.

Purpose:
    This module asks new players once whether they want to learn the game first.
    Experienced players can skip it with one key press.
    The practice floor stays in the title menu for everyone who changes their mind.

Description:
    PracticeOffer shows a MenuList with the practice first.
    The is_open flag tells the title screen to send events here.
    Its handle_event method returns the chosen option, and Esc closes the window without one.
"""

from __future__ import annotations

import pygame

from aog.audio.interface_sounds import InterfaceSounds
from aog.rendering.constants import SCREEN_WIDTH
from aog.ui.menu_list import MenuList
from aog.ui.theme import UiTheme
from aog.ui.theme.close_button import CloseButton

LEARN, SKIP = "Practice first", "Skip"
WINDOW = pygame.Rect(SCREEN_WIDTH // 2 - 200, 230, 400, 200)


class PracticeOffer:
    def __init__(self, theme: UiTheme, sounds: InterfaceSounds) -> None:
        self._theme = theme
        self._sounds = sounds
        self.is_open = False
        self.menu = MenuList(theme, sounds)

    def ask(self) -> None:
        self.is_open = True
        self.menu.show((LEARN, SKIP))

    def handle_event(self, event: pygame.event.Event) -> str | None:
        event = CloseButton.as_escape(event, WINDOW)
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            self._sounds.back()
            self.is_open = False
            return None
        option = self.menu.handle_event(event)
        if option is not None:
            self.is_open = False
        return option

    def draw(self, screen: pygame.Surface, clock: float) -> None:
        if not self.is_open:
            return
        theme, x = self._theme, WINDOW.centerx
        theme.frames.dim(screen, (6, 5, 12, 190))
        theme.frames.window(screen, WINDOW)
        CloseButton.draw(screen, WINDOW)
        theme.headings.draw(screen, "New here?", x, WINDOW.y + 24, 34)
        theme.frames.divider(screen, WINDOW.x + 40, WINDOW.y + 74, WINDOW.w - 80)
        self.menu.draw(screen, x, WINDOW.y + 96, clock)
