"""
Classes or Structs:
    ArgumentScript: The lines two arguing monsters say to each other.

Purpose:
    This module describes an argument that the player can listen to from the dark.
    The words live in a data file, so new arguments need no code.
    Some arguments only suit certain monsters, such as two goblins.

Description:
    ArgumentScript is a frozen slotted dataclass filled from arguments json.
    The two monsters take turns, starting with the one that has the lower id.
    An empty kinds tuple means that anyone who can talk may use the script.
"""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True, slots=True)
class ArgumentScript:
    lines: tuple[str, ...]
    kinds: tuple[str, ...] = field(default=())

    def suits(self, *kinds: str) -> bool:
        return not self.kinds or all(kind in self.kinds for kind in kinds)
