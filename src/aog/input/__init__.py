"""
Classes or Structs:
    None

Purpose:
    This package maps raw keyboard events to named game actions.
    Keeping key bindings in one place makes them easy to read and change.
    States ask it what a key means instead of checking key codes themselves.

Description:
    InputAction is an enum of everything a key can ask the game to do.
    KeyMapper translates pygame key events into an InputAction and an optional direction.
    The binding tables live in this package's constants module.
"""

from __future__ import annotations

from aog.input.input_action import InputAction
from aog.input.key_mapper import KeyMapper, MappedKey

__all__ = ["InputAction", "KeyMapper", "MappedKey"]
