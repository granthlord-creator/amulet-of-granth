"""
Classes or Structs:
    EquipPreview: Works out how wearing a bag item would change the player's numbers.

Purpose:
    This module tells the player whether an item is better before they spend a turn on it.
    Tooltips only listed the worn item's name, so players had to do the maths themselves.
    It also picks the slot that a double-click would use, so preview and action agree.

Description:
    EquipPreview equips the item on a throwaway copy of the player with the real EquipmentSystem.
    It then compares the derived stats of the copy and the original.
    The live player is never touched, so this is safe while hovering.
"""

from __future__ import annotations

from dataclasses import replace

from aog.content.content_registry import ContentRegistry
from aog.ecs.base_system import BaseSystem
from aog.ecs.entity import Entity
from aog.systems.derived_stats import DerivedStats
from aog.systems.equipment_system import EquipmentSystem
from aog.systems.stats_system import StatsSystem


class EquipPreview(BaseSystem):
    def __init__(
        self, content: ContentRegistry, stats: StatsSystem, equipment: EquipmentSystem
    ) -> None:
        super().__init__(content)
        self._stats = stats
        self._equipment = equipment

    def slot_for(self, player: Entity, key: str) -> str:
        """The first free slot an item fits in, or its main slot when all are taken."""
        slots = self._content.item(key).slots
        return next((slot for slot in slots if slot not in player.equipment), slots[0])

    @staticmethod
    def carrying(player: Entity, key: str) -> tuple[Entity, int]:
        """A copy of the player with one more item in the bag, and its place there."""
        cells = player.inventory.cells
        # The second extra cell takes a shield that a two-handed weapon pushes out.
        bag = replace(player.inventory, cells=[*cells, key, None])
        return replace(player, inventory=bag), len(cells)

    def wearing(self, player: Entity, bag_index: int) -> Entity | None:
        """A copy of the player wearing the item, or None when it cannot be worn."""
        key = player.inventory.cells[bag_index]
        if key is None or self._content.item(key).consumable:
            return None
        double = replace(
            player,
            health=replace(player.health),
            equipment=replace(player.equipment, slots=dict(player.equipment.slots)),
            inventory=replace(player.inventory, cells=list(player.inventory.cells)),
        )
        worn = self._equipment.equip(double, bag_index, self.slot_for(player, key))
        return double if worn else None

    def compare(self, player: Entity, bag_index: int) -> tuple[DerivedStats, DerivedStats] | None:
        """Stats now and after wearing the item, or None when it cannot be worn."""
        double = self.wearing(player, bag_index)
        return None if double is None else (self._stats.derive(player), self._stats.derive(double))
