"""
Classes or Structs:
    InventoryCommandPlanner: Turns drags and double-clicks on gear into commands.

Purpose:
    This module holds the rules of moving gear around the inventory screen.
    Dragging between bag cells sorts the bag, onto a slot equips, and off the panel drops.
    Double-clicking gear puts it on, or takes it off when clicked in a slot.

Description:
    InventoryCommandPlanner sends commands through the InventoryHostProtocol.
    Explanations for refused moves are floated over the player with the host's flash method.
    It holds no state, so the controller can call it for any gesture.
"""

from __future__ import annotations

from aog.commands.base_command import BaseCommand
from aog.commands.drop_from_bag_command import DropFromBagCommand
from aog.commands.drop_worn_item_command import DropWornItemCommand
from aog.commands.equip_command import EquipCommand
from aog.commands.move_in_bag_command import MoveInBagCommand
from aog.commands.sort_bag_command import SortBagCommand
from aog.commands.store_weapon_command import StoreWeaponCommand
from aog.commands.swap_worn_slots_command import SwapWornSlotsCommand
from aog.commands.unequip_command import FIRST_FREE, UnequipCommand
from aog.content.constants import SLOT_NAMES
from aog.rendering.constants import GREY
from aog.ui.inventory.cell_ref import CellRef
from aog.ui.inventory.constants import SPARE_HANDS
from aog.ui.inventory.inventory_host_protocol import InventoryHostProtocol
from aog.ui.inventory.inventory_layout import InventoryLayout


class InventoryCommandPlanner:
    def __init__(self, host: InventoryHostProtocol) -> None:
        self._host = host

    def act(self, command: BaseCommand) -> None:
        if self._host.act(command):
            return
        reason = self._refusal(command)
        self._host.flash(reason or "Can't do that", GREY)

    def sort(self) -> None:
        if not self._host.act(SortBagCommand()):
            self._host.flash("Already tidy", GREY)

    def _refusal(self, command: BaseCommand) -> str | None:
        if not isinstance(command, EquipCommand):
            return None
        player = self._host.world.player
        key = player.inventory.cells[command.bag_index]
        return None if key is None else self._host.rules.gear_rules.forbidden(player, key)

    def wear_or_remove(self, ref: CellRef) -> None:
        """Double-click on gear: a slot takes it off, a bag cell puts it on."""
        player = self._host.world.player
        if ref.slot in SPARE_HANDS:
            self.act(StoreWeaponCommand(SPARE_HANDS[ref.slot]))
            return
        if not ref.is_bag:
            self.act(UnequipCommand(ref.slot, FIRST_FREE))
            return
        key = player.inventory.cells[ref.bag_index]
        slot = self._host.rules.preview.slot_for(player, key)
        self.act(EquipCommand(ref.bag_index, slot))

    def drop(self, source: CellRef, target: CellRef | None, off_panel: bool) -> None:
        player = self._host.world.player
        key = InventoryLayout.item_at(player, source)
        if key is None:
            return
        if source.slot in SPARE_HANDS or (target is not None and target.slot in SPARE_HANDS):
            self._move_spare(source, target)
            return
        if target is None:
            if off_panel:
                self.act(
                    DropFromBagCommand(source.bag_index)
                    if source.is_bag
                    else DropWornItemCommand(source.slot)
                )
            return
        if target == source:
            return
        item = self._host.rules.content.item(key)
        if source.is_bag and target.is_bag:
            self.act(MoveInBagCommand(source.bag_index, target.bag_index))
        elif source.is_bag:
            if target.slot in item.slots:
                self.act(EquipCommand(source.bag_index, target.slot))
            elif item.consumable:
                self._host.flash("Double-click to use it", GREY)
            else:
                self._wrong_slot(target.slot)
        elif target.is_bag:
            self._unequip_into(source.slot, target.bag_index)
        elif target.slot in item.slots:
            self.act(SwapWornSlotsCommand(source.slot, target.slot))
        else:
            self._wrong_slot(target.slot)

    def _move_spare(self, source: CellRef, target: CellRef | None) -> None:
        """Drag to or from the second weapon set, which only talks to the bag."""
        if target is None or target == source:
            return
        if source.slot in SPARE_HANDS and target.is_bag:
            self.act(StoreWeaponCommand(SPARE_HANDS[source.slot]))
        elif not source.is_bag:
            self._host.flash("Use Switch to change sets", GREY)
        elif self._host.rules.sets.allowed(self._host.world.player):
            self.act(StoreWeaponCommand(SPARE_HANDS[target.slot], source.bag_index))

    def _unequip_into(self, slot: str, bag_index: int) -> None:
        other = self._host.world.player.inventory.cells[bag_index]
        if other is None:
            self.act(UnequipCommand(slot, bag_index))
        elif slot in self._host.rules.content.item(other).slots:
            self.act(EquipCommand(bag_index, slot))
        else:
            self.act(UnequipCommand(slot, FIRST_FREE))

    def _wrong_slot(self, slot: str) -> None:
        self._host.flash(f"That doesn't go in the {SLOT_NAMES[slot]} slot", GREY)
