"""
Classes or Structs:
    HotbarPowers: Frozen dataclass with the abilities and spells on the hotbar and their keys.

Purpose:
    This module decides which power answers to which number key.
    Abilities and spells have a row each, so learning one never moves the other.
    The keyboard and the drawing ask the same value, so a button always shows its real key.

Description:
    The front row uses the plain number keys, and the back row uses Shift with them.
    Abilities stand in front unless the player's settings put the spells there.
    A hero without spells has only one row, which always uses the plain keys.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class HotbarPowers:
    abilities: tuple[str, ...] = ()
    spells: tuple[str, ...] = ()
    spells_first: bool = False

    @property
    def front(self) -> tuple[str, ...]:
        """The powers on the plain number keys."""
        return self.spells if self._spells_in_front else self.abilities

    @property
    def back(self) -> tuple[str, ...]:
        """The powers on Shift and a number key."""
        return self.abilities if self._spells_in_front else self.spells

    @property
    def _spells_in_front(self) -> bool:
        return bool(self.spells) and self.spells_first

    def at(self, number: int, shifted: bool) -> str | None:
        """The power on a number key, counted from zero."""
        row = self.back if shifted else self.front
        return row[number] if 0 <= number < len(row) else None
