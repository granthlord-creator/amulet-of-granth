"""
Classes or Structs:
    TravelMode: Input mode while the travel window is open.

Purpose:
    This module lets the player pick a floor or a place with the mouse or the keyboard.
    One click is enough, because a trip can always be taken back or walked again.
    The travel key, Escape, a right click or the close button leave without a trip.

Description:
    TravelMode is a concrete State of the playing screen's State pattern.
    It asks the TravelView what was chosen and hands the place to the PlayerController.
    The game stands still while it is open, and everything runs on the main thread.
"""

from __future__ import annotations

import pygame

from aog.input.constants import ARROW_STEPS, MENU_CONFIRM_KEYS
from aog.input.input_action import InputAction
from aog.input.key_bindings import KeyBindings
from aog.states.playing.modes.base_play_mode import BasePlayMode
from aog.states.playing.play_outcome import PlayOutcome
from aog.states.playing.player_controller import PlayerController
from aog.ui.travel.travel_view import WINDOW, TravelView


class TravelMode(BasePlayMode):
    window = WINDOW

    def __init__(
        self, controller: PlayerController, view: TravelView, keys: KeyBindings
    ) -> None:
        self._controller = controller
        self._view = view
        self._keys = keys

    def handle_event(self, event: pygame.event.Event) -> PlayOutcome | None:
        c, view = self._controller, self._view
        if event.type == pygame.KEYDOWN:
            self._on_key(event)
        elif event.type == pygame.MOUSEMOTION:
            view.pointer.release()
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 3:
            c.travel_open = False
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            c.set_out(view.place_at(event.pos))
        return None

    def _on_key(self, event: pygame.event.Event) -> None:
        c, view = self._controller, self._view
        binding = self._keys.find(event.key, getattr(event, "mod", 0))
        action = binding.action if binding is not None else InputAction.NONE
        if event.key == pygame.K_ESCAPE or action is InputAction.OPEN_TRAVEL:
            c.travel_open = False
        elif event.key in MENU_CONFIRM_KEYS:
            c.set_out(view.place_at(view.pointer.pos))
        elif event.key in ARROW_STEPS:
            view.walk(ARROW_STEPS[event.key])
        elif action is InputAction.MOVE and binding is not None:
            view.walk(binding.direction)
