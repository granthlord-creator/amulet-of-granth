"""
Classes or Structs:
    EquipmentSystem: Moves items between the bag and the equipment slots.

Purpose:
    This module enforces the rules of wearing gear.
    Two-handed weapons push the off-hand item back into the bag, and the bag must have room.
    It also finds the main weapon that enchant scrolls work on.

Description:
    EquipmentSystem swaps a bag cell with a slot and moves displaced items into free bag cells.
    It refuses the swap when the bag cannot hold everything that must come off.
    Health is clamped after gear changes so losing a Vitality item never leaves you above maximum.
"""

from __future__ import annotations

from aog.content.constants import HAND_SLOTS
from aog.content.content_registry import ContentRegistry
from aog.ecs.base_system import BaseSystem
from aog.ecs.entity import Entity
from aog.systems.stats_system import StatsSystem


class EquipmentSystem(BaseSystem):
    def __init__(self, content: ContentRegistry, stats: StatsSystem) -> None:
        super().__init__(content)
        self._stats = stats

    def equip(self, player: Entity, bag_index: int, slot: str) -> bool:
        assert player.inventory is not None and player.equipment is not None
        cells, worn = player.inventory.cells, player.equipment.slots
        key = cells[bag_index]
        assert key is not None
        displaced: list[str] = []
        if self._content.item(key).two_handed and "hand2" in worn:
            displaced.append("hand2")
        if slot == "hand2" and "hand1" in worn and self._content.item(worn["hand1"]).two_handed:
            displaced.append("hand1")
        free = player.inventory.free_cells()
        if len(displaced) > len(free):
            return False
        old = worn.get(slot)
        cells[bag_index] = old
        worn[slot] = key
        for name in displaced:
            cells[free.pop(0)] = worn.pop(name)
        self._stats.clamp_hp(player)
        return True

    def main_weapon_slot(self, player: Entity) -> str | None:
        assert player.equipment is not None
        for slot in HAND_SLOTS:
            key = player.equipment.get(slot)
            if key is not None and self._content.item(key).kind == "weapon":
                return slot
        return None
