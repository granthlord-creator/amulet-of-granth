"""
Classes or Structs:
    KeyChord: Turns a key and Shift into one number and back.

Purpose:
    This module doubles the number of keys that can carry an action.
    A growing roguelike needs more commands than there are plain letters.
    Shift with a letter can be shown, changed and saved like any other key.

Description:
    KeyChord is a stateless helper that adds one high bit to the key code.
    No real key code uses that bit, so plain keys keep their old numbers in settings files.
    KeyBindings looks for the chord first and for the plain key after that.
"""

from __future__ import annotations

import pygame

SHIFT_BIT = 1 << 28


class KeyChord:
    @staticmethod
    def shift(key: int) -> int:
        return key | SHIFT_BIT

    @classmethod
    def of(cls, key: int, mod: int) -> int:
        return cls.shift(key) if mod & pygame.KMOD_SHIFT else key

    @staticmethod
    def plain(chord: int) -> int:
        return chord & ~SHIFT_BIT

    @staticmethod
    def is_shifted(chord: int) -> bool:
        return bool(chord & SHIFT_BIT)
