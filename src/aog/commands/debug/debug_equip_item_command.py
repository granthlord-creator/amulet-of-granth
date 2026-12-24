"""
Classes or Structs:
    DebugEquipItemCommand: Wears any item straight from the armory in one of its slots.

Purpose:
    This module lets the tester equip weapons, ammunition and armour without using the bag.
    Class and race gear restrictions are ignored so every weapon can be tried.
    Whatever the item pushes out goes back to the bag, or vanishes when the bag is full.

Description:
    DebugEquipItemCommand is a BaseDebugCommand recorded as debug_equip with a key and a slot.
    An empty slot means the first slot listed by the item template.
    Two-handed weapons clear the off hand and an off-hand item clears a two-handed main hand.
"""

from __future__ import annotations

from aog.commands.base_command import Record
from aog.commands.debug.base_debug_command import BaseDebugCommand
from aog.core.base_event import BaseEvent
from aog.core.item_key import ItemKey
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.events.inventory_changed_event import InventoryChangedEvent
from aog.events.item_equipped_event import ItemEquippedEvent
from aog.systems.game_rules import GameRules


class DebugEquipItemCommand(BaseDebugCommand):
    def __init__(self, key: str, slot: str = "") -> None:
        super().__init__()
        self.key, self.slot = str(key), str(slot)

    def to_record(self) -> Record:
        return ["debug_equip", self.key, self.slot]

    def _cheat(self, world: World, rules: GameRules, events: list[BaseEvent]) -> bool:
        player = world.player
        content = rules.content
        if ItemKey.base_of(self.key) not in content.items or player.equipment is None:
            return False
        slots = content.item(self.key).slots
        slot = self.slot or (slots[0] if slots else "")
        if slot not in slots:
            return False
        worn = player.equipment.slots
        displaced = [slot]
        if content.item(self.key).two_handed:
            displaced.append("hand2")
        if slot == "hand2" and "hand1" in worn and content.item(worn["hand1"]).two_handed:
            displaced.append("hand1")
        for name in displaced:
            if name in worn:
                self._stash(player, worn.pop(name))
        worn[slot] = self.key
        rules.stats.clamp_hp(player)
        events += [ItemEquippedEvent(player.eid, self.key), InventoryChangedEvent()]
        world.log(f"[debug] Equipped {rules.naming.name(world, self.key)} ({slot}).")
        return True

    @staticmethod
    def _stash(player: Entity, key: str) -> None:
        inventory = player.inventory
        if inventory is not None and inventory.first_free() >= 0:
            inventory.cells[inventory.first_free()] = key
