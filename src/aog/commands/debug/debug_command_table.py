"""
Classes or Structs:
    None

Purpose:
    This module lists every debug command by its record tag.
    CommandFactory merges the table so debug actions replay like normal ones.
    Every tag starts with debug_ so debug records are easy to spot.

Description:
    DEBUG_COMMANDS maps each debug_ tag to its BaseDebugCommand subclass.
    It is a plain dictionary read by the CommandFactory's Factory table.
    The commands themselves refuse to run outside a debug arena world.
"""

from __future__ import annotations

from aog.commands.base_command import BaseCommand
from aog.commands.debug.debug_clear_monsters_command import DebugClearMonstersCommand
from aog.commands.debug.debug_equip_item_command import DebugEquipItemCommand
from aog.commands.debug.debug_flag_command import DebugFlagCommand
from aog.commands.debug.debug_give_item_command import DebugGiveItemCommand
from aog.commands.debug.debug_learn_spell_command import DebugLearnSpellCommand
from aog.commands.debug.debug_restore_command import DebugRestoreCommand
from aog.commands.debug.debug_set_level_command import DebugSetLevelCommand
from aog.commands.debug.debug_set_stat_command import DebugSetStatCommand
from aog.commands.debug.debug_spawn_command import DebugSpawnCommand
from aog.commands.debug.debug_spawn_ring_command import DebugSpawnRingCommand

DEBUG_COMMANDS: dict[str, type[BaseCommand]] = {
    "debug_spawn": DebugSpawnCommand,
    "debug_ring": DebugSpawnRingCommand,
    "debug_clear": DebugClearMonstersCommand,
    "debug_learn": DebugLearnSpellCommand,
    "debug_give": DebugGiveItemCommand,
    "debug_equip": DebugEquipItemCommand,
    "debug_flag": DebugFlagCommand,
    "debug_restore": DebugRestoreCommand,
    "debug_level": DebugSetLevelCommand,
    "debug_stat": DebugSetStatCommand,
}
