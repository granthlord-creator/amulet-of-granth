"""
Classes or Structs:
    EnchantWeaponEffect: Scroll of Enchant Weapon, adding one point of weapon damage.

Purpose:
    This module makes the main weapon a little stronger.
    Enchantment is capped so a weapon cannot grow without limit.
    The bonus is stored in the item key and shows in the weapon's name.

Description:
    EnchantWeaponEffect implements BaseItemEffect using the EquipmentSystem to find the main weapon.
    It rewrites the worn item's key with a plus one higher, up to the configured maximum.
    A GearEnchantedEvent with the word plus drives the glow effect.
"""

from __future__ import annotations

from aog.content.constants import HAND_SLOTS
from aog.content.content_registry import ContentRegistry
from aog.content.gear_rank_catalog import GearRankCatalog
from aog.core.base_event import BaseEvent
from aog.core.item_key import ItemKey
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.events.gear_enchanted_event import GearEnchantedEvent
from aog.systems.equipment_system import EquipmentSystem
from aog.systems.item_cells import ItemCells
from aog.systems.item_effects.base_item_effect import BaseItemEffect
from aog.systems.item_naming_system import ItemNamingSystem


class EnchantWeaponEffect(BaseItemEffect):
    def __init__(
        self, content: ContentRegistry, equipment: EquipmentSystem, naming: ItemNamingSystem
    ) -> None:
        self._content = content
        self._equipment = equipment
        self._naming = naming

    def _slots(self, player: Entity) -> list[str]:
        """The main weapon first, then an orb."""
        weapon = self._equipment.main_weapon_slot(player)
        orbs = [
            slot
            for slot in HAND_SLOTS
            if (key := player.equipment.get(slot))
            and slot != weapon
            and self._content.item(key).kind == "offhand"
            and GearRankCatalog.is_magic(self._content.item(key))
        ]
        return ([weapon] if weapon else []) + orbs

    def choices(
        self, world: World, player: Entity, bag_index: int, chosen: tuple[int, ...]
    ) -> tuple[int, ...]:
        slots = self._slots(player)
        return () if chosen or len(slots) < 2 else tuple(ItemCells.of_slot(s) for s in slots)

    def is_valid_target(
        self, world: World, player: Entity, bag_index: int, target: tuple[int, ...]
    ) -> bool:
        return not target or ItemCells.slot(target[0]) in self._slots(player)

    def apply(
        self, world: World, player: Entity, target: tuple[int, ...], events: list[BaseEvent]
    ) -> None:
        assert player.equipment is not None
        slots = self._slots(player)
        if not slots:
            world.log("Your hands glow for a moment, but you hold no weapon.")
            return
        slot = ItemCells.slot(target[0]) if target else slots[0]
        noun = "weapon" if slot == self._equipment.main_weapon_slot(player) else "orb"
        key = ItemKey.parse(player.equipment.slots[slot])
        if key.plus >= self._content.max_enchant(player.equipment.slots[slot]):
            world.log(f"Your {noun} can hold no more power.")
            return
        player.equipment.slots[slot] = key.with_plus(key.plus + 1).text
        events.append(GearEnchantedEvent(player.eid, key.element or "plus"))
        world.log(f"Your {noun} is now: {self._naming.name(world, player.equipment.slots[slot])}!")
