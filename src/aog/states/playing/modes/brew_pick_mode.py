"""
Classes or Structs:
    BrewPickMode: Input mode while the Alchemist chooses what goes into a bomb.

Purpose:
    This module sends input to the small potion list above the Bomb button.
    A click or a number key chooses, and aiming starts right away.
    Pressing anywhere else closes the list without using anything up.

Description:
    BrewPickMode is a concrete State of the playing screen's State pattern.
    It asks the BrewPickerPanel which row was hit and tells the PlayerController.
    The number keys follow the player's own hotbar bindings, and Space takes the first row.
"""

from __future__ import annotations

import pygame

from aog.input.input_action import InputAction
from aog.input.key_bindings import KeyBindings
from aog.states.playing.modes.base_play_mode import BasePlayMode
from aog.states.playing.modes.targeting_mode import NEAREST_KEYS
from aog.states.playing.play_outcome import PlayOutcome
from aog.states.playing.player_controller import PlayerController
from aog.ui.brew_picker_panel import BrewPickerPanel


class BrewPickMode(BasePlayMode):
    def __init__(
        self, controller: PlayerController, panel: BrewPickerPanel, keys: KeyBindings
    ) -> None:
        self._controller = controller
        self._panel = panel
        self._keys = keys

    def handle_event(self, event: pygame.event.Event) -> PlayOutcome | None:
        c = self._controller
        if event.type == pygame.KEYDOWN:
            binding = self._keys.lookup(event.key)
            if event.key in NEAREST_KEYS:
                c.pick_brew(0)
            elif event.key == pygame.K_ESCAPE:
                c.brew_options = ()
            elif binding is not None and binding.action is InputAction.ABILITY:
                c.pick_brew(binding.slot)
        elif event.type == pygame.MOUSEBUTTONDOWN:
            row = self._panel.hit(c.brew_options, event.pos) if event.button == 1 else None
            if row is None:
                c.brew_options = ()
            else:
                c.pick_brew(row)
        return None
