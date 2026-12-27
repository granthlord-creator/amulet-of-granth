"""
Classes or Structs:
    PauseMode: Input mode while the pause menu is open.

Purpose:
    This module turns the choices of the pause menu into actions.
    The run does not react to any key while the menu is open.
    Escape closes the menu again, so pressing it twice changes nothing.

Description:
    PauseMode is a concrete State that forwards events to the MenuList inside PauseMenu.
    It returns PlayOutcome values for leaving to the title or closing the game.
    Saving is done by PlayingState when it receives such an outcome.
"""

from __future__ import annotations

import pygame

from aog.states.playing.modes.base_play_mode import BasePlayMode
from aog.states.playing.play_outcome import PlayOutcome
from aog.states.playing.player_controller import PlayerController
from aog.ui.pause_menu import HELP, QUIT, SETTINGS, TITLE, WINDOW, PauseMenu


class PauseMode(BasePlayMode):
    window = WINDOW

    def __init__(self, controller: PlayerController, pause: PauseMenu) -> None:
        self._controller = controller
        self._pause = pause

    def handle_event(self, event: pygame.event.Event) -> PlayOutcome | None:
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            self._controller.paused = False
            return None
        option = self._pause.menu.handle_event(event)
        if option is None:
            return None
        if option == SETTINGS:
            self._controller.settings_open = True
            return None
        self._controller.paused = False
        self._pause.menu.selected = 0
        if option == HELP:
            self._controller.show_help = True
        elif option == TITLE:
            return PlayOutcome.TITLE
        elif option == QUIT:
            return PlayOutcome.QUIT
        return None
