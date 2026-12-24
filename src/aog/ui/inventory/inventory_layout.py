"""
Classes or Structs:
    InventoryLayout: Finds cell rectangles and what lies under the mouse.

Purpose:
    This module keeps the screen geometry of the bag and gear slots in one place.
    Both drawing and mouse handling need the same rectangles.
    It also looks up which item sits in a referenced cell.

Description:
    InventoryLayout computes rectangles from the constants in this package.
    The hit method returns a CellRef for a mouse position, or None.
    The item_at method reads the player's bag or equipment for a CellRef.
"""

from __future__ import annotations

import pygame

from aog.content.constants import SLOTS
from aog.ecs.entity import Entity
from aog.ui.inventory.cell_ref import CellRef
from aog.ui.inventory.constants import (
    BAG_COLS,
    BAG_ORIGIN,
    CELL,
    CELL_GAP,
    SLOT,
    SLOT_POS,
    SPARE_HANDS,
    SPARE_POS,
)


class InventoryLayout:
    def __init__(self, bag_size: int) -> None:
        self.bag_size = bag_size

    @staticmethod
    def bag_rect(index: int) -> pygame.Rect:
        column, row = index % BAG_COLS, index // BAG_COLS
        return pygame.Rect(
            BAG_ORIGIN[0] + column * (CELL + CELL_GAP),
            BAG_ORIGIN[1] + row * (CELL + CELL_GAP),
            CELL,
            CELL,
        )

    @staticmethod
    def slot_rect(slot: str) -> pygame.Rect:
        place = SLOT_POS[slot] if slot in SLOT_POS else SPARE_POS[slot]
        return pygame.Rect(*place, SLOT, SLOT)

    def hit(self, pos: tuple[int, int]) -> CellRef | None:
        for slot in (*SLOTS, *SPARE_POS):
            if self.slot_rect(slot).collidepoint(pos):
                return CellRef.worn(slot)
        for index in range(self.bag_size):
            if self.bag_rect(index).collidepoint(pos):
                return CellRef.bag(index)
        return None

    @staticmethod
    def item_at(player: Entity, ref: CellRef | None) -> str | None:
        if ref is None:
            return None
        if ref.is_bag:
            return player.inventory.cells[ref.bag_index]
        if ref.slot in SPARE_HANDS:
            return player.equipment.spare.get(SPARE_HANDS[ref.slot])
        return player.equipment.get(ref.slot)
