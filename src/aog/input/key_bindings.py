"""
Classes or Structs:
    KeyBindings: The player's own choice of keys for every game action.

Purpose:
    This module lets the player put any action on the key they like.
    Taking a key that is in use swaps the two actions, so nothing ever loses its key.
    A damaged or older settings file falls back to the defaults for the missing parts.

Description:
    KeyBindings maps the names in BINDINGS to key codes and keeps a reverse index for look-ups.
    The first key of an action is its main key, which is the one shown on the screen.
    It converts itself to and from plain lists of numbers for the settings file.
"""

from __future__ import annotations

from typing import Any

import pygame

from aog.input.input_action import InputAction
from aog.input.key_binding import BINDINGS, RESERVED_KEYS, KeyBinding
from aog.input.key_chord import KeyChord

STAIRS_CHORD = KeyChord.shift(pygame.K_PERIOD)


class KeyBindings:
    def __init__(self) -> None:
        self._keys: dict[str, tuple[int, ...]] = {}
        self._owners: dict[int, KeyBinding] = {}
        self.reset()

    def reset(self) -> None:
        self._set({binding.name: binding.keys for binding in BINDINGS})

    def lookup(self, key: int) -> KeyBinding | None:
        return self._owners.get(key)

    def find(self, key: int, mod: int) -> KeyBinding | None:
        """The action of a key press; Shift only matters where it has a meaning of its own."""
        return self.lookup(KeyChord.of(key, mod)) or self.lookup(key)

    def of(self, name: str) -> tuple[int, ...]:
        return self._keys[name]

    def free_for(self, name: str, key: int) -> bool:
        """Whether a key can be given to an action without breaking the hotbar."""
        if not self.allowed(key):
            return False
        if not KeyChord.is_shifted(key):
            return True
        plain = self.lookup(KeyChord.plain(key))
        hotbar = plain is not None and plain.action is InputAction.ABILITY
        return not hotbar and not name.startswith("slot_") and key != STAIRS_CHORD

    def main(self, name: str) -> int | None:
        keys = self._keys[name]
        return keys[0] if keys else None

    def has(self, name: str) -> bool:
        return name in self._keys

    def triggers(self, name: str, key: int) -> bool:
        """True when the key belongs to the named action."""
        return key in self._keys[name]

    @staticmethod
    def allowed(key: int) -> bool:
        return KeyChord.plain(key) not in RESERVED_KEYS

    def rebind(self, name: str, key: int) -> KeyBinding | None:
        """Give the action a new main key; returns the action it swapped keys with."""
        owner, table = self.lookup(key), dict(self._keys)
        old, extras = table[name][:1], table[name][1:]
        if owner is not None and owner.name == name:
            table[name] = (key, *(k for k in table[name] if k != key))
            self._set(table)
            return None
        swapped = None
        if owner is not None:
            rest = tuple(k for k in table[owner.name] if k != key)
            if self.main(owner.name) == key:
                rest, swapped = old + rest, owner
            table[owner.name] = rest
        table[name] = (key, *extras)
        self._set(table)
        return swapped

    def to_record(self) -> dict[str, list[int]]:
        return {name: list(keys) for name, keys in self._keys.items()}

    def load(self, record: Any) -> None:
        """Use saved keys where they are valid and defaults for everything else."""
        saved = record if isinstance(record, dict) else {}
        table: dict[str, tuple[int, ...]] = {}
        taken: set[int] = set()
        for use_saved in (True, False):
            for binding in BINDINGS:
                keys = saved.get(binding.name)
                valid = isinstance(keys, list) and all(type(key) is int for key in keys)
                if valid is not use_saved:
                    continue
                source = keys if use_saved else binding.keys
                free = [k for k in dict.fromkeys(source) if k not in taken and self.allowed(k)]
                table[binding.name] = tuple(free)
                if not free:
                    table[binding.name] = self._spare_key(binding, table)
                taken.update(free)
        self._set(table)

    @staticmethod
    def _spare_key(binding: KeyBinding, table: dict[str, tuple[int, ...]]) -> tuple[int, ...]:
        """An action newer than the settings file may take a second key from an older one."""
        for name, keys in table.items():
            spare = next((key for key in keys[1:] if key in binding.keys), None)
            if spare is not None:
                table[name] = tuple(key for key in keys if key != spare)
                return (spare,)
        return ()

    def _set(self, table: dict[str, tuple[int, ...]]) -> None:
        self._keys = table
        self._owners = {
            key: binding for binding in BINDINGS for key in table.get(binding.name, ())
        }
