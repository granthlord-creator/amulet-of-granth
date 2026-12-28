"""
Classes or Structs:
    NewGameWarning: Window that asks before a new game replaces a saved run.

Purpose:
    This module keeps a run from being lost to one careless click.
    There is only one save, so a new hero takes the place of the old one.
    Naming the hero and the floor shows the player what is at stake.

Description:
    NewGameWarning shows a MenuList with the safe answer first.
    It is open while it holds the SaveSummary of the waiting run.
    Its handle_event method returns True once the player really wants a new game.
"""

from __future__ import annotations

import pygame

from aog.audio.interface_sounds import InterfaceSounds
from aog.content.content_registry import ContentRegistry
from aog.persistence.save_summary import SaveSummary
from aog.rendering.constants import SCREEN_WIDTH
from aog.ui.menu_list import MenuList
from aog.ui.theme import UiTheme
from aog.ui.theme.close_button import CloseButton
from aog.ui.theme.constants import BODY, BRASS_LIGHT, MUTED

KEEP, REPLACE = "Keep my run", "Start a new hero"
WINDOW = pygame.Rect(SCREEN_WIDTH // 2 - 310, 190, 620, 326)


class NewGameWarning:
    def __init__(self, theme: UiTheme, sounds: InterfaceSounds) -> None:
        self._theme = theme
        self._sounds = sounds
        self._summary: SaveSummary | None = None
        self.menu = MenuList(theme, sounds)

    @property
    def is_open(self) -> bool:
        return self._summary is not None

    def ask(self, summary: SaveSummary) -> None:
        self._summary = summary
        self.menu.show((KEEP, REPLACE))

    def handle_event(self, event: pygame.event.Event) -> bool:
        """True when the old run may go; any other answer closes the window."""
        event = CloseButton.as_escape(event, WINDOW)
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            self._sounds.back()
            self._summary = None
            return False
        option = self.menu.handle_event(event)
        if option is not None:
            self._summary = None
        return option == REPLACE

    @staticmethod
    def describe(summary: SaveSummary, content: ContentRegistry) -> str:
        kind = summary.choice.kind(content)
        return f"{kind}, level {summary.level}, {content.place_name(summary.floor)}"

    def draw(self, screen: pygame.Surface, content: ContentRegistry, clock: float) -> None:
        if self._summary is None:
            return
        theme, x = self._theme, WINDOW.centerx
        theme.frames.dim(screen, (6, 5, 12, 190))
        theme.frames.window(screen, WINDOW)
        CloseButton.draw(screen, WINDOW)
        theme.headings.draw(screen, "A hero is still waiting", x, WINDOW.y + 24, 34)
        theme.frames.divider(screen, WINDOW.x + 40, WINDOW.y + 74, WINDOW.w - 80)
        hero = self.describe(self._summary, content)
        name = self._summary.choice.full_name(content)
        theme.text.draw(screen, name, (x, WINDOW.y + 92), BRASS_LIGHT, 26, center=True)
        theme.text.draw(screen, hero, (x, WINDOW.y + 118), BODY, center=True)
        loss = "Starting anew would end this run for good."
        theme.text.draw(screen, loss, (x, WINDOW.y + 150), MUTED, center=True)
        self.menu.draw(screen, x, WINDOW.y + 186, clock)
        note = "The old run stays until the new one begins."
        theme.text.draw(screen, note, (x, WINDOW.y + 282), MUTED, center=True)
