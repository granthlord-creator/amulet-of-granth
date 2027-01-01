"""
Classes or Structs:
    EnchantArmorEffect: Scroll of Enchant Armor, adding Defense to body armour.

Purpose:
    This module makes the worn body armour a little tougher.
    Enchantment is capped so armour cannot grow without limit.
    Good armour makes a real difference in this deliberately hard game.

Description:
    EnchantArmorEffect implements BaseItemEffect and rewrites the armour slot's item key.
    The StatsSystem counts the plus of non-weapon gear as extra Defense, ENCHANT_DEFENSE for each.
    A GearEnchantedEvent with the word plus drives the glow effect.
"""

from __future__ import annotations

from aog.content import modifier_keys as mk
from aog.systems.traits.gear_defense import GearDefense
from aog.systems.traits.modifier_system import ModifierSystem
from aog.content.content_registry import ContentRegistry
from aog.core.base_event import BaseEvent
from aog.core.item_key import ItemKey
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.events.gear_enchanted_event import GearEnchantedEvent
from aog.systems.item_effects.base_item_effect import BaseItemEffect
from aog.systems.item_naming_system import ItemNamingSystem


class EnchantArmorEffect(BaseItemEffect):
    def __init__(
        self, content: ContentRegistry, naming: ItemNamingSystem, modifiers: ModifierSystem
    ) -> None:
        self._content = content
        self._modifiers = modifiers
        self._naming = naming

    def apply(
        self, world: World, player: Entity, target: tuple[int, ...], events: list[BaseEvent]
    ) -> None:
        assert player.equipment is not None
        worn = player.equipment.slots
        if "armor" not in worn:
            world.log("Your skin tingles. You wear no armor to enchant.")
            return
        key = ItemKey.parse(worn["armor"])
        if key.plus >= self._content.max_enchant(worn["armor"]):
            world.log("Your armor can hold no more power.")
            return
        worn["armor"] = key.with_plus(key.plus + 1).text
        events.append(GearEnchantedEvent(player.eid, "plus"))
        world.log(f"Your armor is now: {self._naming.name(world, worn['armor'])}!")
        if self._modifiers.of(player).has(mk.SECOND_HANDS):
            self._help_out(world, worn)

    def _help_out(self, world: World, worn: dict[str, str]) -> None:
        """A Second Pair of Hands improves the weakest of the other armour pieces."""
        others = [
            slot
            for slot, key in worn.items()
            if slot != "armor"
            and GearDefense.of(self._content.item(key), 0)
            and not self._content.item(key).relic
            and ItemKey.parse(key).plus < self._content.max_enchant(key)
        ]
        if others:
            slot = min(others, key=lambda s: (ItemKey.parse(worn[s]).plus, s))
            key = ItemKey.parse(worn[slot])
            worn[slot] = key.with_plus(key.plus + 1).text
            world.log(f"The second pair of hands adds: {self._naming.name(world, worn[slot])}!")
