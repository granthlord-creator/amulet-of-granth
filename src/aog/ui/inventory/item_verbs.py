"""
Classes or Structs:
    ItemVerb: One thing the player can do with an item, with its letter.
    ItemVerbs: Lists everything that can be done with one item.

Purpose:
    This module puts all uses of an item in one list for the keyboard.
    Everything that dragging does with the mouse has a letter here.
    Uses that make no sense for the item are left out.

Description:
    ItemVerbs is a Factory that binds each verb to the InventoryController.
    The most common use comes first, so Enter twice does the usual thing.
    The commands are the same as for the mouse, so the rules live in one place.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import TYPE_CHECKING

from aog.commands.equip_command import EquipCommand
from aog.commands.finish_gear_command import FinishGearCommand
from aog.commands.offer_gear_command import OfferGearCommand
from aog.commands.pour_potion_command import PourPotionCommand
from aog.commands.store_weapon_command import StoreWeaponCommand
from aog.content.constants import SLOT_NAMES
from aog.ecs.world import World
from aog.systems.faith.offerings import Offerings
from aog.systems.game_rules import GameRules
from aog.ui.inventory.cell_ref import CellRef
from aog.ui.inventory.constants import SPARE_HANDS

if TYPE_CHECKING:
    from aog.ui.inventory.inventory_controller import InventoryController

USE_WORDS = {"potion": ("q", "Drink"), "scroll": ("r", "Read"), "tome": ("r", "Read")}


@dataclass(frozen=True, slots=True)
class ItemVerb:
    letter: str
    label: str
    run: Callable[[], None]


class ItemVerbs:
    @classmethod
    def of(
        cls, bag: InventoryController, world: World, rules: GameRules, ref: CellRef
    ) -> tuple[ItemVerb, ...]:
        key = bag.item_at(ref)
        if key is None:
            return ()
        planner = bag.planner
        drop = ItemVerb("d", "Drop", lambda: planner.drop(ref, None, True))
        if not ref.is_bag:
            off = ItemVerb("t", "Take off", lambda: planner.wear_or_remove(ref))
            if ref.slot in SPARE_HANDS:
                return (off,)
            if rules.faith.finishing.wanted(world.hero, rules.modifiers.of(world.hero), key):
                finish = FinishGearCommand(ref.slot)
                done = ItemVerb("f", "Let Gorrum finish it", lambda: planner.act(finish))
                return (off, done, drop)
            return (off, drop)
        item = rules.content.item(key)
        if item.consumable:
            letter, word = USE_WORDS[item.kind]
            verbs = [ItemVerb(letter, word, lambda: bag.use(ref.bag_index))]
            if bag.pourable(ref):
                pour = PourPotionCommand(ref.bag_index)
                verbs.append(ItemVerb("p", "Pour into bombs", lambda: planner.act(pour)))
        else:
            verbs = cls._gear(bag, world, rules, ref, key)
        if Offerings.wanted(world.hero, rules.content, key):
            offer = OfferGearCommand(ref.bag_index)
            verbs.append(ItemVerb("g", "Give to Gorrum", lambda: planner.act(offer)))
        if item.relic:
            return (*verbs, drop)
        destroy = ItemVerb("x", "Destroy", lambda: bag.guard.request(ref))
        return (*verbs, drop, destroy)

    @staticmethod
    def _gear(
        bag: InventoryController, world: World, rules: GameRules, ref: CellRef, key: str
    ) -> list[ItemVerb]:
        planner, player, index = bag.planner, world.player, ref.bag_index
        item, usual = rules.content.item(key), rules.preview.slot_for(player, key)
        word = "Wield" if item.kind == "weapon" else "Wear"
        verbs = [ItemVerb("w", word, lambda: planner.wear_or_remove(ref))]
        other = next((slot for slot in item.slots if slot != usual), None)
        if other is not None:
            place = "other ring" if item.kind == "ring" else SLOT_NAMES[other].lower()
            equip = EquipCommand(index, other)
            verbs.append(ItemVerb("o", f"{word}: {place}", lambda: planner.act(equip)))
        hands = [hand for hand in SPARE_HANDS.values() if hand in item.slots]
        if hands and rules.sets.allowed(player):
            free = [hand for hand in hands if hand not in player.equipment.spare]
            store = StoreWeaponCommand((free or hands)[0], index)
            verbs.append(ItemVerb("s", "Second set", lambda: planner.act(store)))
        return verbs
