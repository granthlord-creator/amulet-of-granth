"""
Classes or Structs:
    CellRef: Frozen reference to one bag cell or one gear slot.

Purpose:
    This module names a place on the inventory screen.
    Drags start at one place and end at another, and clicks hit a place.
    A small value type keeps the gesture logic readable.

Description:
    CellRef is a frozen slotted dataclass that is either a bag index or a slot name.
    The bag and worn class methods build each kind, and is_bag tells them apart.
    Being frozen, references can be compared and stored safely.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class CellRef:
    bag_index: int = -1
    slot: str = ""

    @classmethod
    def bag(cls, index: int) -> CellRef:
        return cls(bag_index=index)

    @classmethod
    def worn(cls, slot: str) -> CellRef:
        return cls(slot=slot)

    @property
    def is_bag(self) -> bool:
        return not self.slot
