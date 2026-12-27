"""
Classes or Structs:
    None

Purpose:
    This package holds the cheats of the debug arena as replayable commands.
    Spawning monsters, granting spells and gear and flipping god mode all change the world.
    Making them commands keeps the timeline, rewind and future peeks consistent.

Description:
    BaseDebugCommand is a free Command that refuses to run unless the world has DebugFlags.
    DEBUG_COMMANDS maps each debug_ record tag to its command class for the CommandFactory.
    The module re-exports the base class, the table and every concrete command.
"""

from __future__ import annotations

from aog.commands.debug.base_debug_command import DEBUG_TAG_PREFIX, BaseDebugCommand
from aog.commands.debug.debug_clear_monsters_command import DebugClearMonstersCommand
from aog.commands.debug.debug_command_table import DEBUG_COMMANDS
from aog.commands.debug.debug_equip_item_command import DebugEquipItemCommand
from aog.commands.debug.debug_flag_command import FROZEN_AI, GOD_MODE, DebugFlagCommand
from aog.commands.debug.debug_give_item_command import DebugGiveItemCommand
from aog.commands.debug.debug_learn_spell_command import ALL_SPELLS, DebugLearnSpellCommand
from aog.commands.debug.debug_restore_command import (
    RESTORE_COOLDOWNS,
    RESTORE_HP,
    RESTORE_MANA,
    DebugRestoreCommand,
)
from aog.commands.debug.debug_set_level_command import DebugSetLevelCommand
from aog.commands.debug.debug_set_stat_command import DebugSetStatCommand
from aog.commands.debug.debug_spawn_command import DebugSpawnCommand
from aog.commands.debug.debug_spawn_ring_command import DebugSpawnRingCommand

__all__ = [
    "ALL_SPELLS",
    "DEBUG_COMMANDS",
    "DEBUG_TAG_PREFIX",
    "FROZEN_AI",
    "GOD_MODE",
    "RESTORE_COOLDOWNS",
    "RESTORE_HP",
    "RESTORE_MANA",
    "BaseDebugCommand",
    "DebugClearMonstersCommand",
    "DebugEquipItemCommand",
    "DebugFlagCommand",
    "DebugGiveItemCommand",
    "DebugLearnSpellCommand",
    "DebugRestoreCommand",
    "DebugSetLevelCommand",
    "DebugSetStatCommand",
    "DebugSpawnCommand",
    "DebugSpawnRingCommand",
]
