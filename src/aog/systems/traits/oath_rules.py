"""
Classes or Structs:
    OathRules: Decides whether a Paladin still keeps the oath on this floor.

Purpose:
    This module holds the promise that gives a Paladin holy powers.
    Poison breaks it, whether it comes from a potion or from a Venom weapon.
    A broken oath ends every Holy Ground and allows no new one until the next new floor.

Description:
    OathRules is a small Strategy shared by potions, equipment and the ability.
    The broken oath is a floor counter, so a new floor forgives it.
    Only heroes who know Holy Ground have an oath to break.
"""

from __future__ import annotations

from aog.content.content_registry import ContentRegistry
from aog.core.item_key import ItemKey
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.systems.crafts.holy_ground_rules import HolyGroundRules
from aog.systems.traits.modifier_system import ModifierSystem

OATH_COUNTER = "oath_broken"
OATH_ABILITY = "holy_ground"


class OathRules:
    def __init__(self, content: ContentRegistry, modifiers: ModifierSystem) -> None:
        self._content = content
        self._modifiers = modifiers

    def is_broken(self, world: World, player: Entity) -> bool:
        return bool(world.floor_counters.get(OATH_COUNTER)) or self._holds_venom(player)

    def break_it(self, world: World, player: Entity) -> None:
        if OATH_ABILITY not in self._modifiers.ability_keys(player):
            return
        if not world.floor_counters.get(OATH_COUNTER):
            world.floor_counters[OATH_COUNTER] = 1
            HolyGroundRules.banish(world)
            world.log("You have broken your oath! Holy Ground fails you until the next floor.")

    def check_gear(self, world: World, player: Entity) -> None:
        if self._holds_venom(player):
            self.break_it(world, player)

    def _holds_venom(self, player: Entity) -> bool:
        if player.equipment is None:
            return False
        for key in player.equipment.slots.values():
            item = self._content.item(key)
            if item.kind == "weapon" and "venom" in (ItemKey.parse(key).element, item.element):
                return True
        return False
