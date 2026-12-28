"""
Classes or Structs:
    MappedKey: Frozen result of mapping one key press.
    KeyMapper: Translates pygame key events into InputActions.

Purpose:
    This module separates which key was pressed from what it means.
    The player can move every action to another key without touching the rest of the game.
    A few keys keep their meaning, so leaving, saving and confirming always work.

Description:
    KeyMapper checks the fixed keys first and then asks the player's KeyBindings.
    Movement keys carry a direction, and ability keys a slot number and whether Shift is held.
    It is stateless and runs on the main thread inside event handling.
"""

from __future__ import annotations

from dataclasses import dataclass

import pygame

from aog.input.constants import CONFIRM_KEYS
from aog.input.input_action import InputAction
from aog.input.key_bindings import KeyBindings


@dataclass(frozen=True, slots=True)
class MappedKey:
    action: InputAction
    direction: tuple[int, int] = (0, 0)
    slot: int = -1
    shifted: bool = False
    key: int = 0


class KeyMapper:
    def __init__(self, bindings: KeyBindings | None = None) -> None:
        self.bindings = bindings if bindings is not None else KeyBindings()

    def action(self, key: int) -> InputAction:
        """What a key means on its own, used for keys that are held or released."""
        binding = self.bindings.lookup(key)
        return binding.action if binding is not None else InputAction.NONE

    def map(self, key: int, mod: int, run_over: bool) -> MappedKey:
        """Map a pressed key; run_over is True on the death or victory screen."""
        if key == pygame.K_ESCAPE:
            return MappedKey(InputAction.QUIT)
        if key == pygame.K_s and mod & pygame.KMOD_CTRL:
            return MappedKey(InputAction.SAVE)
        if run_over and key in CONFIRM_KEYS:
            again = mod & pygame.KMOD_SHIFT
            return MappedKey(InputAction.RESTART if again else InputAction.CONFIRM)
        if key == pygame.K_PERIOD and mod & pygame.KMOD_SHIFT:
            return MappedKey(InputAction.STAIRS)
        binding = self.bindings.find(key, mod)
        if binding is None:
            return MappedKey(InputAction.NONE)
        shifted = bool(mod & pygame.KMOD_SHIFT)
        return MappedKey(binding.action, binding.direction, binding.slot, shifted, key)
