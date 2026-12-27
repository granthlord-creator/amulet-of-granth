"""
Classes or Structs:
    ItemCells: Reads and writes any place where the hero carries an item, by number.

Purpose:
    This module lets a recorded command name a worn item as easily as one in the bag.
    Scrolls that change or destroy a chosen item need both kinds of places.
    Plain numbers keep the replay files small and readable.

Description:
    Bag cells use their own index, and worn slots count down from minus one.
    ItemCells is stateless and only touches the components of the given entity.
    Commands, item effects and the bag screen all share it, so they always agree.
"""

from __future__ import annotations

from aog.content.constants import SLOTS
from aog.ecs.entity import Entity


class ItemCells:
    @staticmethod
    def of_slot(slot: str) -> int:
        return -1 - SLOTS.index(slot)

    @staticmethod
    def slot(code: int) -> str:
        """The worn slot behind a number, or an empty text for a bag cell."""
        return SLOTS[-1 - code] if -len(SLOTS) <= code < 0 else ""

    @classmethod
    def read(cls, player: Entity, code: int) -> str | None:
        slot = cls.slot(code)
        if slot:
            return player.equipment.slots.get(slot)
        return player.inventory.cells[code] if player.inventory.is_valid(code) else None

    @classmethod
    def write(cls, player: Entity, code: int, key: str | None) -> None:
        slot = cls.slot(code)
        if not slot:
            player.inventory.cells[code] = key
        elif key is None:
            player.equipment.slots.pop(slot, None)
        else:
            player.equipment.slots[slot] = key

    @classmethod
    def all(cls, player: Entity) -> dict[int, str]:
        """Every carried item with its number."""
        worn = {cls.of_slot(slot): key for slot, key in player.equipment.slots.items()}
        bag = {index: key for index, key in enumerate(player.inventory.cells) if key}
        return worn | bag
