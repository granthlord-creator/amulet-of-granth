"""
Classes or Structs:
    ElementalEnchantEffect: Scroll of Enchantment, giving the main weapon a random element.

Purpose:
    This module imbues the main weapon with Fire, Frost, Venom or Storm.
    The new element is always different from the one the weapon already has.
    Elements change how hits behave, from burning damage to lightning procs.

Description:
    ElementalEnchantEffect implements BaseItemEffect and rolls with the world's random stream.
    It rewrites the worn item's key with the new element after a tilde.
    A GearEnchantedEvent carrying the element key colours the visual effect.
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


class ElementalEnchantEffect(BaseItemEffect):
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
        element = world.rng.choice([e for e in self._content.elements if e != key.element])
        player.equipment.slots[slot] = key.with_element(element).text
        events.append(GearEnchantedEvent(player.eid, element))
        world.log(f"Your weapon is now: {self._naming.name(world, player.equipment.slots[slot])}!")
