"""
Classes or Structs:
    MappedKey: Frozen result of mapping one key press.
    KeyMapper: Translates pygame key events into InputActions.

Purpose:
    This module decides what each key press means during play.
    Some keys depend on modifiers, such as Ctrl with S to save and Shift with period for stairs.
    Enter means stairs while alive but continue on the death or victory screen.

Description:
    KeyMapper checks the binding tables in priority order and returns a MappedKey.
    MappedKey carries the action plus a direction for moves or an ability slot number.
    It is pure logic with no state, so it is easy to test.
"""

from __future__ import annotations

from dataclasses import dataclass

import pygame

from aog.input.constants import (
    ABILITY_KEYS,
    BAG_KEYS,
    CONFIRM_KEYS,
    HELP_KEYS,
    MOVE_KEYS,
    PEEK_KEYS,
    REWIND_KEY,
    SPELLBOOK_KEYS,
    WAIT_KEYS,
)
from aog.input.input_action import InputAction


@dataclass(frozen=True, slots=True)
class MappedKey:
    action: InputAction
    direction: tuple[int, int] = (0, 0)
    slot: int = -1


class KeyMapper:
    def map(self, key: int, mod: int, run_over: bool) -> MappedKey:
        """Map a pressed key; run_over is True on the death or victory screen."""
        if key == pygame.K_ESCAPE:
            return MappedKey(InputAction.QUIT)
        if key in HELP_KEYS:
            return MappedKey(InputAction.HELP)
        if key == pygame.K_s and mod & pygame.KMOD_CTRL:
            return MappedKey(InputAction.SAVE)
        if run_over and key in CONFIRM_KEYS:
            return MappedKey(InputAction.CONFIRM)
        if key in BAG_KEYS:
            return MappedKey(InputAction.OPEN_BAG)
        if key in SPELLBOOK_KEYS:
            return MappedKey(InputAction.OPEN_SPELLBOOK)
        if key in CONFIRM_KEYS or (key == pygame.K_PERIOD and mod & pygame.KMOD_SHIFT):
            return MappedKey(InputAction.STAIRS)
        return self._play_key(key)

    @staticmethod
    def _play_key(key: int) -> MappedKey:
        if key == REWIND_KEY:
            return MappedKey(InputAction.REWIND)
        if key in PEEK_KEYS:
            return MappedKey(InputAction.PEEK)
        if key in ABILITY_KEYS:
            return MappedKey(InputAction.ABILITY, slot=ABILITY_KEYS[key])
        if key == pygame.K_g:
            return MappedKey(InputAction.PICK_UP)
        if key == pygame.K_o:
            return MappedKey(InputAction.EXPLORE)
        if key == pygame.K_SPACE:
            return MappedKey(InputAction.AUTO_ATTACK)
        if key in WAIT_KEYS:
            return MappedKey(InputAction.WAIT)
        if key in MOVE_KEYS:
            return MappedKey(InputAction.MOVE, direction=MOVE_KEYS[key])
        return MappedKey(InputAction.NONE)
