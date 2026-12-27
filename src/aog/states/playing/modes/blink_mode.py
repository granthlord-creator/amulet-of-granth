"""
Classes or Structs:
    BlinkMode: Input mode for choosing where a Scroll of Blink sends you.

Purpose:
    This module lets the player aim a blink with the mouse.
    A left click picks the target tile and a right click or Escape cancels.
    Cancelling an unread scroll still uses it up, because you already read it.

Description:
    BlinkMode is a concrete State that forwards clicks to the PlayerController.
    The Camera converts the click position to a tile.
    It runs on the main thread like all input handling.
"""

from __future__ import annotations

import pygame

from aog.rendering.camera import Camera
from aog.states.playing.modes.base_play_mode import BasePlayMode
from aog.states.playing.play_outcome import PlayOutcome
from aog.states.playing.player_controller import PlayerController


class BlinkMode(BasePlayMode):
    def __init__(self, controller: PlayerController, camera: Camera) -> None:
        self._controller = controller
        self._camera = camera

    def handle_event(self, event: pygame.event.Event) -> PlayOutcome | None:
        escape = event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE
        if escape or (event.type == pygame.MOUSEBUTTONDOWN and event.button == 3):
            self._controller.cancel_blink()
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            self._controller.blink_at(self._camera.screen_to_tile(*event.pos))
        return None
