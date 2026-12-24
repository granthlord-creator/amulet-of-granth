"""
Classes or Structs:
    None

Purpose:
    This package holds every action the player can take, as a Command object.
    Input handlers, the autopilot and save replays all produce commands instead of changing the
    world.
    That single entry point is what makes rewind, peek and replay exact.

Description:
    BaseCommand defines execute, undo and to_record for all commands.
    Timed commands advance world time, while free commands only rearrange gear.
    CommandFactory rebuilds commands from saved records.
"""

from __future__ import annotations

from aog.commands.base_command import BaseCommand
from aog.commands.command_factory import CommandFactory
from aog.commands.drop_from_bag_command import DropFromBagCommand
from aog.commands.drop_worn_item_command import DropWornItemCommand
from aog.commands.equip_command import EquipCommand
from aog.commands.move_command import MoveCommand
from aog.commands.move_in_bag_command import MoveInBagCommand
from aog.commands.pick_up_command import PickUpCommand
from aog.commands.rest_command import RestCommand
from aog.commands.sort_bag_command import SortBagCommand
from aog.commands.swap_worn_slots_command import SwapWornSlotsCommand
from aog.commands.take_stairs_command import TakeStairsCommand
from aog.commands.unequip_command import UnequipCommand
from aog.commands.use_ability_command import UseAbilityCommand
from aog.commands.use_item_command import UseItemCommand
from aog.commands.wait_command import WaitCommand

__all__ = [
    "BaseCommand",
    "CommandFactory",
    "DropFromBagCommand",
    "DropWornItemCommand",
    "EquipCommand",
    "MoveCommand",
    "MoveInBagCommand",
    "PickUpCommand",
    "RestCommand",
    "SortBagCommand",
    "SwapWornSlotsCommand",
    "TakeStairsCommand",
    "UnequipCommand",
    "UseAbilityCommand",
    "UseItemCommand",
    "WaitCommand",
]
