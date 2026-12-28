"""
Classes or Structs:
    CursorKeys: Moves the map cursor with the player's own movement keys.

Purpose:
    This module makes the cursor feel the same in every mode that uses it.
    The movement keys move it by one tile, and with Shift by five.
    Tab jumps to the next enemy or point of interest, and with Shift to the one before.

Description:
    CursorKeys is a small helper that the look, aim and blink modes share.
    It tells its caller whether the event was meant for the cursor.
    Moving the mouse hides the cursor, so the mouse takes over at once.
"""

from __future__ import annotations

from collections.abc import Callable, Sequence

import pygame

from aog.core.types import Point
from aog.input.input_action import InputAction
from aog.input.key_bindings import KeyBindings
from aog.states.playing.map_cursor import MapCursor

STRIDE = 5


class CursorKeys:
    def __init__(
        self,
        cursor: MapCursor,
        keys: KeyBindings,
        spots: Callable[[], Sequence[Point]],
    ) -> None:
        self._cursor = cursor
        self._keys = keys
        self._spots = spots

    def handle(self, event: pygame.event.Event) -> bool:
        if event.type == pygame.MOUSEMOTION:
            self._cursor.hide()
            return True
        if event.type != pygame.KEYDOWN:
            return False
        shifted = bool(getattr(event, "mod", 0) & pygame.KMOD_SHIFT)
        if event.key == pygame.K_TAB:
            self._cursor.cycle(self._spots(), back=shifted)
            return True
        binding = self._keys.lookup(event.key)
        if binding is None or binding.action is not InputAction.MOVE:
            return False
        self._cursor.move(binding.direction, STRIDE if shifted else 1)
        return True
