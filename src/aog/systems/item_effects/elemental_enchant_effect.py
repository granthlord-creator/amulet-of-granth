"""
Classes or Structs:
    ElementalEnchantEffect: Scroll of Enchantment, giving a plain weapon a random element.

Purpose:
    This module imbues a plain melee weapon with Fire, Frost, Venom or Storm.
    Weapons that are special already keep what they have, so nothing is ever overwritten.
    Elements change how hits behave, from burning damage to lightning procs.

Description:
    ElementalEnchantEffect implements BaseItemEffect and rolls with the world's random stream.
    It rewrites the worn item's key with the new element after a tilde.
    A GearEnchantedEvent carrying the element key colours the visual effect.
"""

from __future__ import annotations

from aog.content.constants import HAND_SLOTS
from aog.content.content_registry import ContentRegistry
from aog.core.base_event import BaseEvent
from aog.core.item_key import ItemKey
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.events.gear_enchanted_event import GearEnchantedEvent
from aog.systems.item_effects.base_item_effect import BaseItemEffect
from aog.systems.item_naming_system import ItemNamingSystem

NO_WEAPON = "You hold no plain melee weapon for this."


class ElementalEnchantEffect(BaseItemEffect):
    def __init__(self, content: ContentRegistry, naming: ItemNamingSystem) -> None:
        self._content = content
        self._naming = naming

    def waste(self, player: Entity) -> str | None:
        return NO_WEAPON if self._plain_weapon(player) is None else None

    def _plain_weapon(self, player: Entity) -> str | None:
        """The first hand with a melee weapon that has no rank and no element yet."""
        assert player.equipment is not None
        for slot in HAND_SLOTS:
            key = player.equipment.get(slot)
            if key is None or ItemKey.parse(key).element:
                continue
            item = self._content.item(key)
            melee = item.kind == "weapon" and not item.is_launcher
            if melee and not (item.rank or item.element or item.unique):
                return slot
        return None

    def apply(
        self, world: World, player: Entity, target: tuple[int, ...], events: list[BaseEvent]
    ) -> None:
        assert player.equipment is not None
        slot = self._plain_weapon(player)
        if slot is None:
            world.log(f"Your hands glow for a moment. {NO_WEAPON}")
            return
        key = ItemKey.parse(player.equipment.slots[slot])
        element = world.rng.choice(list(self._content.elements))
        player.equipment.slots[slot] = key.with_element(element).text
        events.append(GearEnchantedEvent(player.eid, element))
        world.log(f"Your weapon is now: {self._naming.name(world, player.equipment.slots[slot])}!")
