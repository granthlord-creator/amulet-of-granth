"""
Classes or Structs:
    InventoryComponent: The player's bag as a fixed list of cells.

Purpose:
    This module stores the items the player carries but does not wear.
    The bag has a fixed number of cells so the player can arrange it like a grid.
    Empty cells hold None so positions survive saving and rewinding.

Description:
    InventoryComponent is a mutable slotted dataclass wrapping a list of optional item keys.
    The first_free method finds the first empty cell or returns minus one.
    Commands validate indexes before they change any cell.
"""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(slots=True)
class InventoryComponent:
    cells: list[str | None] = field(default_factory=list)

    def first_free(self) -> int:
        for index, key in enumerate(self.cells):
            if key is None:
                return index
        return -1

    def free_cells(self) -> list[int]:
        return [index for index, key in enumerate(self.cells) if key is None]

    def is_valid(self, index: int) -> bool:
        return 0 <= index < len(self.cells)

    def count(self) -> int:
        return sum(1 for key in self.cells if key)
