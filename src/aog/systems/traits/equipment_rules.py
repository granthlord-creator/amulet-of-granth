"""
Classes or Structs:
    EquipmentRules: Says which items a character's race, class or mutations forbid.

Purpose:
    This module enforces gear limits such as a Minotaur's horns or a Berserker's pride.
    Equipping, starting gear and new mutations all ask the same question here.
    A forbidden item gets a reason the message log can show to the player.

Description:
    EquipmentRules reads the summed Modifiers from ModifierSystem and the item templates.
    The forbidden method returns a reason string, or None when the item may be worn.
    The strip method moves now-forbidden worn items into the bag or onto the floor.
"""

from __future__ import annotations

from aog.systems.faith.relic_rules import RelicRules
from aog.content import modifier_keys as mk
from aog.content.content_registry import ContentRegistry
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.systems.traits.modifier_system import ModifierSystem
from aog.systems.traits.oath_rules import OathRules

DEMONIC = "demonic_"
HEAVENLY = "heavenly_"


class EquipmentRules:
    def __init__(self, content: ContentRegistry, modifiers: ModifierSystem) -> None:
        self._content = content
        self._modifiers = modifiers
        self.oath = OathRules(content, modifiers)

    def forbidden(self, player: Entity, key: str) -> str | None:
        mods = self._modifiers.of(player)
        item = self._content.item(key)
        if item.relic:
            return RelicRules.refusal(player, item)
        if item.kind == "helmet" and mods.has(mk.NO_HELMET):
            return "Your horns will not fit under a helmet."
        if item.shield and mods.has(mk.NO_SHIELD):
            return "You scorn shields. Fight with both hands!"
        if item.lifesteal and mods.has(mk.NO_VAMPIRIC):
            return "Your oath forbids gear that drinks blood."
        if item.kind != "weapon":
            return None
        if mods.has(mk.NO_DEMONIC) and item.key.startswith(DEMONIC):
            return "Your oath forbids Demonic weapons."
        if mods.has(mk.NO_HEAVENLY) and item.key.startswith(HEAVENLY):
            return "The Heavenly metal burns your hands."
        return None

    def strip(self, world: World, player: Entity) -> None:
        """Take off worn items that are now forbidden, into the bag or onto the floor."""
        assert player.equipment is not None and player.inventory is not None
        for slot, key in list(player.equipment.slots.items()):
            reason = self.forbidden(player, key)
            if reason is None:
                continue
            del player.equipment.slots[slot]
            index = player.inventory.first_free()
            point = player.position.point
            if index >= 0:
                player.inventory.cells[index] = key
            elif point not in world.floor_items:
                world.floor_items[point] = key
            world.log(f"{reason} You take off the {self._content.item(key).name}.")
