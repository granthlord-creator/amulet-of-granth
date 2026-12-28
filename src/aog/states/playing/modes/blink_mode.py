"""
Classes or Structs:
    BlinkMode: Input mode for choosing where a Scroll of Blink sends you.

Purpose:
    This module lets the player aim a blink with the mouse or the keyboard.
    A left click or Enter confirms the spot, and a right click or Escape cancels.
    An unknown scroll is still used up on cancel, because reading it revealed it.

Description:
    BlinkMode is a concrete State that forwards the chosen tile to the PlayerController.
    CursorKeys moves the shared MapCursor, and the camera turns clicks into tiles.
    The refusal for a bad spot comes from the PlayerController.
"""

from __future__ import annotations

import pygame

from aog.input.constants import MENU_CONFIRM_KEYS
from aog.input.key_bindings import KeyBindings
from aog.rendering.camera import Camera
from aog.states.playing.cursor_keys import CursorKeys
from aog.states.playing.modes.base_play_mode import BasePlayMode
from aog.states.playing.play_outcome import PlayOutcome
from aog.states.playing.player_controller import PlayerController


class BlinkMode(BasePlayMode):
    def __init__(self, controller: PlayerController, camera: Camera, keys: KeyBindings) -> None:
        self._controller = controller
        self._camera = camera
        self._cursor = CursorKeys(controller.aim.cursor, keys, controller.aim.spots)

    def handle_event(self, event: pygame.event.Event) -> PlayOutcome | None:
        c, tile = self._controller, self._controller.aim.cursor.tile
        if self._cursor.handle(event):
            return None
        is_key = event.type == pygame.KEYDOWN
        escape = is_key and event.key == pygame.K_ESCAPE
        if escape or (event.type == pygame.MOUSEBUTTONDOWN and event.button == 3):
            c.cancel_blink()
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            c.blink_at(self._camera.screen_to_tile(*event.pos))
        elif is_key and event.key in MENU_CONFIRM_KEYS and tile is not None:
            c.blink_at(tile)
        if c.blink_for is None:
            c.aim.cursor.hide()
        return None
