"""
Classes or Structs:
    CommandFactory: Rebuilds commands from their saved records.

Purpose:
    This module turns the JSON action list of a save file back into command objects.
    Loading a game replays these commands from the seed to rebuild the exact world.
    Unknown or malformed records are rejected instead of crashing the replay.

Description:
    CommandFactory is a Factory with a table from record tag to command class.
    The tag descend is accepted as an old spelling of stairs.
    Debug arena commands join the table under debug_ tags and are passed their arguments too.
"""

from __future__ import annotations

import logging
from collections.abc import Sequence

from aog.commands.base_command import BaseCommand
from aog.commands.buy_command import BuyCommand
from aog.commands.cast_spell_command import CastSpellCommand
from aog.commands.choose_item_command import ChooseItemCommand
from aog.commands.choose_perk_command import ChoosePerkCommand
from aog.commands.choose_stat_command import ChooseStatCommand
from aog.commands.choose_talent_command import ChooseTalentCommand
from aog.commands.debug.debug_command_table import DEBUG_COMMANDS
from aog.commands.destroy_item_command import DestroyItemCommand
from aog.commands.drop_from_bag_command import DropFromBagCommand
from aog.commands.drop_worn_item_command import DropWornItemCommand
from aog.commands.equip_command import EquipCommand
from aog.commands.finish_gear_command import FinishGearCommand
from aog.commands.fire_ranged_command import FireRangedCommand
from aog.commands.look_over_command import LookOverCommand
from aog.commands.make_potion_command import MakePotionCommand
from aog.commands.memorize_spell_command import MemorizeSpellCommand
from aog.commands.move_command import MoveCommand
from aog.commands.move_in_bag_command import MoveInBagCommand
from aog.commands.offer_gear_command import OfferGearCommand
from aog.commands.pick_up_command import PickUpCommand
from aog.commands.pour_potion_command import PourPotionCommand
from aog.commands.pray_command import PrayCommand
from aog.commands.rest_command import RestCommand
from aog.commands.send_echo_command import SendEchoCommand
from aog.commands.sort_bag_command import SortBagCommand
from aog.commands.store_weapon_command import StoreWeaponCommand
from aog.commands.swap_worn_slots_command import SwapWornSlotsCommand
from aog.commands.take_stairs_command import TakeStairsCommand
from aog.commands.throw_brew_command import ThrowBrewCommand
from aog.commands.unequip_command import UnequipCommand
from aog.commands.use_ability_command import UseAbilityCommand
from aog.commands.use_item_command import UseItemCommand
from aog.commands.wait_command import WaitCommand
from aog.commands.use_portal_command import UsePortalCommand

logger = logging.getLogger(__name__)

COMMANDS: dict[str, type[BaseCommand]] = {
    "move": MoveCommand,
    "wait": WaitCommand,
    "rest": RestCommand,
    "pickup": PickUpCommand,
    "stairs": TakeStairsCommand,
    "descend": TakeStairsCommand,
    "ability": UseAbilityCommand,
    "throw_brew": ThrowBrewCommand,
    "make": MakePotionCommand,
    "equip": EquipCommand,
    "unequip": UnequipCommand,
    "drop_slot": DropWornItemCommand,
    "use": UseItemCommand,
    "pour": PourPotionCommand,
    "store": StoreWeaponCommand,
    "inv_move": MoveInBagCommand,
    "sort_bag": SortBagCommand,
    "slot_swap": SwapWornSlotsCommand,
    "drop_inv": DropFromBagCommand,
    "destroy_inv": DestroyItemCommand,
    "perk": ChoosePerkCommand,
    "stat": ChooseStatCommand,
    "talent": ChooseTalentCommand,
    "take": ChooseItemCommand,
    "cast": CastSpellCommand,
    "fire": FireRangedCommand,
    "memorize": MemorizeSpellCommand,
    "send_echo": SendEchoCommand,
    "pray": PrayCommand,
    "portal": UsePortalCommand,
    "offer": OfferGearCommand,
    "finish": FinishGearCommand,
    "buy": BuyCommand,
    "look_over": LookOverCommand,
    **DEBUG_COMMANDS,
}


class CommandFactory:
    @staticmethod
    def from_record(record: Sequence[str | int]) -> BaseCommand | None:
        if not record or record[0] not in COMMANDS:
            return None
        try:
            return COMMANDS[str(record[0])](*record[1:])  # type: ignore[arg-type]
        except (TypeError, ValueError):
            logger.warning("bad command record %r", record)
            return None
