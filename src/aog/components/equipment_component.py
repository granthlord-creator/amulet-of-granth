"""
Classes or Structs:
    EquipmentComponent: Items worn in each of the twelve equipment slots, ammunition included.

Purpose:
    This module stores what the player is wearing.
    Worn gear changes stats, shows on the character sprite and costs a turn to change.
    Items are stored as keys, so enchanted gear is just a longer key.

Description:
    EquipmentComponent is a mutable slotted dataclass wrapping a slot to item key dictionary.
    Empty slots are simply missing from the dictionary.
    EquipmentSystem enforces two-handed weapons and slot rules when items are equipped.
"""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(slots=True)
class EquipmentComponent:
    slots: dict[str, str] = field(default_factory=dict)
    spare: dict[str, str] = field(default_factory=dict)

    def get(self, slot: str) -> str | None:
        return self.slots.get(slot)

    def __contains__(self, slot: str) -> bool:
        return slot in self.slots
