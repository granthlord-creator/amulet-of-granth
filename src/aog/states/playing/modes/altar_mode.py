"""
Classes or Structs:
    AltarMode: Input mode while the window of an altar is open.

Purpose:
    This module lets the player read about a god and decide.
    Joining needs a clear yes, so walking onto an altar never does it.
    Escape, a right click or the close button leave without a promise.

Description:
    AltarMode is a concrete State of the playing screen's State pattern.
    Enter or the button sends a PrayCommand through the PlayerController.
    It runs on the main thread and draws nothing itself.
"""

from __future__ import annotations

import pygame

from aog.audio.interface_sounds import InterfaceSounds
from aog.commands.pray_command import PrayCommand
from aog.input.constants import CONFIRM_KEYS
from aog.states.playing.modes.base_play_mode import BasePlayMode
from aog.states.playing.play_outcome import PlayOutcome
from aog.states.playing.player_controller import PlayerController
from aog.ui.faith.altar_view import WINDOW, AltarView


class AltarMode(BasePlayMode):
    window = WINDOW

    def __init__(self, controller: PlayerController, sounds: InterfaceSounds) -> None:
        self._controller = controller
        self._sounds = sounds

    def handle_event(self, event: pygame.event.Event) -> PlayOutcome | None:
        if event.type == pygame.KEYDOWN:
            if event.key in CONFIRM_KEYS:
                self._join()
            elif event.key == pygame.K_ESCAPE:
                self._controller.altar_open = False
        elif event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1 and AltarView.hits_button(event.pos):
                self._join()
            elif event.button == 3:
                self._controller.altar_open = False
        return None

    def _join(self) -> None:
        """Follow the god; at the altar of the hero's own god this only closes the window."""
        controller = self._controller
        god = controller.rules.faith.altar_here(controller.world)
        controller.altar_open = False
        if god is not None and controller.act(PrayCommand(god.key)):
            self._sounds.press()
