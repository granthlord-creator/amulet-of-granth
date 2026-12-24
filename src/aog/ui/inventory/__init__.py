"""
Classes or Structs:
    None

Purpose:
    This package holds the character sheet and bag screen.
    Players equip, unequip, rearrange, drop and use items here with drag and drop.
    Scrolls of Identify pick their target here too.

Description:
    InventoryLayout knows where every cell is, and InventoryView draws the screen.
    InventoryController turns mouse gestures into commands through InventoryCommandPlanner.
    The playing state talks to it through the InventoryHostProtocol.
"""

from __future__ import annotations

from aog.ui.inventory.inventory_controller import InventoryController
from aog.ui.inventory.inventory_host_protocol import InventoryHostProtocol
from aog.ui.inventory.inventory_view import InventoryView

__all__ = ["InventoryController", "InventoryHostProtocol", "InventoryView"]
