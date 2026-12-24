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

from aog.content.content_registry import ContentRegistry
from aog.core.base_event import BaseEvent
from aog.core.item_key import ItemKey
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.events.gear_enchanted_event import GearEnchantedEvent
from aog.systems.equipment_system import EquipmentSystem
from aog.systems.item_effects.base_item_effect import BaseItemEffect
from aog.systems.item_naming_system import ItemNamingSystem


class EnchantWeaponEffect(BaseItemEffect):
    def __init__(
        self, content: ContentRegistry, equipment: EquipmentSystem, naming: ItemNamingSystem
    ) -> None:
        self._content = content
        self._equipment = equipment
        self._naming = naming

    def apply(
        self, world: World, player: Entity, target: tuple[int, ...], events: list[BaseEvent]
    ) -> None:
        assert player.equipment is not None
        slot = self._equipment.main_weapon_slot(player)
        if slot is None:
            world.log("Your hands glow for a moment, but you hold no weapon.")
            return
        key = ItemKey.parse(player.equipment.slots[slot])
        if key.plus >= self._content.max_enchant(player.equipment.slots[slot]):
            world.log("Your weapon can hold no more power.")
            return
        player.equipment.slots[slot] = key.with_plus(key.plus + 1).text
        events.append(GearEnchantedEvent(player.eid, key.element or "plus"))
        world.log(f"Your weapon is now: {self._naming.name(world, player.equipment.slots[slot])}!")
