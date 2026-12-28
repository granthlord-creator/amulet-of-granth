"""
Classes or Structs:
    TargetingMode: Input mode for aiming a spell or a ranged shot.

Purpose:
    This module lets the player pick the tile a spell or arrow is aimed at.
    A left click fires, and Space or Enter fires at the cursor or the nearest enemy.
    A right click or Escape cancels, and a number key or hotbar click switches the action.

Description:
    TargetingMode is a concrete State that forwards confirmations to the AimController.
    The Camera converts clicks to tiles, and CursorKeys moves the cursor with the keyboard.
    It runs on the main thread like all input handling.
"""

from __future__ import annotations

from collections.abc import Callable

import pygame

from aog.input.input_action import InputAction
from aog.input.key_bindings import KeyBindings
from aog.rendering.camera import Camera
from aog.states.playing.aim_controller import AimController
from aog.states.playing.cursor_keys import CursorKeys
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
        hold_rewind: Callable[[bool], None] = lambda held: None,
    ) -> None:
        self._hold_rewind = hold_rewind
        self._keys = keys
        self._aim = aim
        self._camera = camera
        self._hotbar_click = hotbar_click
        self._use_number = use_number
        self._cursor = CursorKeys(aim.cursor, keys, aim.spots)

    def handle_event(self, event: pygame.event.Event) -> PlayOutcome | None:
        if self._rewinds(event):
            return None
        before = self._aim.request
        if not self._cursor.handle(event):
            self._on_event(event)
        if self._aim.request is not before:
            self._aim.cursor.hide()
        return None

    def _rewinds(self, event: pygame.event.Event) -> bool:
        """While an Echo waits for its orders, the rewind key goes further back in time."""
        if event.type not in (pygame.KEYDOWN, pygame.KEYUP):
            return False
        binding = self._keys.lookup(event.key)
        if binding is None or binding.action is not InputAction.REWIND:
            return False
        if event.type == pygame.KEYUP:
            self._hold_rewind(False)
        elif self._aim.sends_echo:
            self._aim.cursor.hide()
            self._hold_rewind(True)
        return True

    def _confirm(self) -> None:
        tile = self._aim.cursor.tile
        if tile is None:
            self._aim.confirm_nearest()
        else:
            self._aim.confirm_target(tile)

    def _on_event(self, event: pygame.event.Event) -> None:
        if event.type == pygame.KEYDOWN:
            binding = self._keys.lookup(event.key)
            if event.key in NEAREST_KEYS or self._keys.triggers("weapon", event.key):
                self._confirm()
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
