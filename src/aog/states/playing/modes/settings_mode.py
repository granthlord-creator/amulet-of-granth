"""
Classes or Structs:
    SettingsMode: State of the playing screen while the settings are open.

Purpose:
    This module lets the player change settings in the middle of a run.
    The run stands still behind the window, so nothing can happen meanwhile.
    Closing the settings returns to the pause menu they were opened from.

Description:
    SettingsMode is a concrete State that passes every event to the SettingsScreen.
    The screen answers False when it wants to close.
    The mode then clears the controller's flag and the pause menu takes over again.
"""

from __future__ import annotations

import pygame

from aog.states.playing.modes.base_play_mode import BasePlayMode
from aog.states.playing.play_outcome import PlayOutcome
from aog.states.playing.player_controller import PlayerController
from aog.ui.settings.settings_screen import SettingsScreen


class SettingsMode(BasePlayMode):
    def __init__(self, controller: PlayerController, screen: SettingsScreen) -> None:
        self._controller = controller
        self._screen = screen

    def handle_event(self, event: pygame.event.Event) -> PlayOutcome | None:
        if not self._screen.handle_event(event):
            self._controller.settings_open = False
        return None
