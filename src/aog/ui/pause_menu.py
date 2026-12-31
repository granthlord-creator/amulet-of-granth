"""
Classes or Structs:
    PauseMenu: Window with the choices for a paused run.

Purpose:
    This module stops Escape from closing the whole game at once.
    One key press too many in the bag used to throw the player out to the desktop.
    Leaving is now a choice, and the menu says what happens to the run.

Description:
    PauseMenu wraps a MenuList with a frame, a title and a note about saving.
    The option names are constants that PauseMode maps to actions.
    The turn, kill and seed numbers live here because they are rarely needed while playing.
"""

from __future__ import annotations

import pygame

from aog.audio.interface_sounds import InterfaceSounds
from aog.rendering.constants import SCREEN_WIDTH
from aog.ui.hud_state import HudState
from aog.ui.menu_list import MenuList
from aog.ui.theme import UiTheme
from aog.ui.theme.close_button import CloseButton
from aog.ui.theme.constants import LOSS, MUTED

RESUME = "Resume"
SETTINGS = "Settings"
HELP = "How to play"
TITLE = "Leave to title"
QUIT = "Close the game"
PAUSE_OPTIONS = (RESUME, SETTINGS, HELP, TITLE, QUIT)
WINDOW = pygame.Rect(SCREEN_WIDTH // 2 - 230, 130, 460, 412)
SAVED_NOTE = "Leaving saves your run."
FALLEN_NOTE = "You have fallen. Leaving ends this run for good."


class PauseMenu:
    def __init__(self, theme: UiTheme, sounds: InterfaceSounds) -> None:
        self._theme = theme
        self.menu = MenuList(theme, sounds, PAUSE_OPTIONS)
        self.note = SAVED_NOTE

    def draw(self, screen: pygame.Surface, hud: HudState) -> None:
        world, text, x = hud.world, self._theme.text, WINDOW.centerx
        self._theme.frames.dim(screen, (6, 5, 12, 170))
        self._theme.frames.window(screen, WINDOW)
        CloseButton.draw(screen, WINDOW)
        self._theme.headings.draw(screen, "Time stands still", x, WINDOW.y + 24, 34)
        self._theme.frames.divider(screen, WINDOW.x + 40, WINDOW.y + 74, WINDOW.w - 80)
        self.menu.draw(screen, x, WINDOW.y + 96, hud.clock)
        alive = world.player.alive
        note = self.note if alive else FALLEN_NOTE
        text.draw(screen, note, (x, WINDOW.y + 326), MUTED if alive else LOSS, center=True)
        facts = f"Turn {world.turn}   Kills {world.kills}   Seed {world.seed}"
        text.draw(screen, facts, (x, WINDOW.y + 364), MUTED, center=True)
