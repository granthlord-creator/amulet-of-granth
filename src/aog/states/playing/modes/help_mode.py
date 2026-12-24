"""
Classes or Structs:
    HelpMode: Input mode while the help screen is open.

Purpose:
    This module keeps the game still while the player reads the help.
    Keys used to move the character behind the help screen without being seen.
    Any key or click now simply closes it.

Description:
    HelpMode is a concrete State that only watches for a key press or a mouse click.
    It clears the show_help flag of the PlayerController and returns no outcome.
    Mouse wheel movement is ignored so scrolling does not close the page by accident.
"""

from __future__ import annotations

import pygame

from aog.states.playing.modes.base_play_mode import BasePlayMode
from aog.states.playing.play_outcome import PlayOutcome
from aog.states.playing.player_controller import PlayerController
from aog.ui.help_overlay import WINDOW

CLICK_BUTTONS = (1, 3)


class HelpMode(BasePlayMode):
    window = WINDOW

    def __init__(self, controller: PlayerController) -> None:
        self._controller = controller

    def handle_event(self, event: pygame.event.Event) -> PlayOutcome | None:
        clicked = event.type == pygame.MOUSEBUTTONDOWN and event.button in CLICK_BUTTONS
        if clicked or event.type == pygame.KEYDOWN:
            self._controller.show_help = False
        return None
