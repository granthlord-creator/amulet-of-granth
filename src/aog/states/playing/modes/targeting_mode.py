"""
Classes or Structs:
    TargetingMode: Input mode for aiming a spell or a ranged shot with the mouse.

Purpose:
    This module lets the player pick the tile a spell or arrow is aimed at.
    A left click fires, and Space or Enter fires at the nearest visible enemy.
    A right click or Escape cancels, and a number key or hotbar click switches the action.

Description:
    TargetingMode is a concrete State that forwards confirmations to the AimController.
    The Camera converts the click position to a tile.
    It runs on the main thread like all input handling.
"""

from __future__ import annotations

from collections.abc import Callable

import pygame

from aog.input.input_action import InputAction
from aog.input.key_bindings import KeyBindings
from aog.rendering.camera import Camera
from aog.states.playing.aim_controller import AimController
from aog.states.playing.modes.base_play_mode import BasePlayMode
from aog.states.playing.play_outcome import PlayOutcome

NEAREST_KEYS = (pygame.K_SPACE, pygame.K_RETURN, pygame.K_KP_ENTER)


class TargetingMode(BasePlayMode):
    def __init__(
        self,
        aim: AimController,
        camera: Camera,
        hotbar_click: Callable[[tuple[int, int]], bool],
        use_number: Callable[[int, bool], None],
        keys: KeyBindings,
    ) -> None:
        self._keys = keys
        self._aim = aim
        self._camera = camera
        self._hotbar_click = hotbar_click
        self._use_number = use_number

    def handle_event(self, event: pygame.event.Event) -> PlayOutcome | None:
        if event.type == pygame.KEYDOWN:
            binding = self._keys.lookup(event.key)
            if event.key in NEAREST_KEYS:
                self._aim.confirm_nearest()
            elif event.key == pygame.K_ESCAPE:
                self._aim.cancel()
            elif binding is not None and binding.action is InputAction.ABILITY:
                self._aim.cancel()
                self._use_number(binding.slot, bool(event.mod & pygame.KMOD_SHIFT))
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 3:
            self._aim.cancel()
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if not self._hotbar_click(event.pos):
                self._aim.confirm_target(self._camera.screen_to_tile(*event.pos))
        return None
