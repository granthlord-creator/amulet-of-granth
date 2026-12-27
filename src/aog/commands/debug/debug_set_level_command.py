"""
Classes or Structs:
    DebugSetLevelCommand: Sets the player's character level directly.

Purpose:
    This module lets the tester try gear and spells at any point of a run's growth.
    Experience is set to the threshold of the chosen level, so the next kill behaves normally.
    Levels outside the progression table are clamped to its range.

Description:
    DebugSetLevelCommand is a BaseDebugCommand recorded as debug_level with the target level.
    It changes only level and experience and grants no level-up stats or perk offers.
    Health is clamped to the new derived maximum, which may have grown or shrunk.
"""

from __future__ import annotations

from aog.commands.base_command import Record
from aog.commands.debug.base_debug_command import BaseDebugCommand
from aog.core.base_event import BaseEvent
from aog.ecs.world import World
from aog.systems.game_rules import GameRules


class DebugSetLevelCommand(BaseDebugCommand):
    def __init__(self, level: int) -> None:
        super().__init__()
        self.level = int(level)

    def to_record(self) -> Record:
        return ["debug_level", self.level]

    def _cheat(self, world: World, rules: GameRules, events: list[BaseEvent]) -> bool:
        player = world.player
        progression = player.progression
        if progression is None:
            return False
        table = rules.content.progression
        level = min(max(1, self.level), table.max_level)
        progression.level = level
        if level < len(table.xp_table):
            progression.xp = table.xp_table[level]
        rules.stats.clamp_hp(player)
        world.log(f"[debug] Level set to {level}.")
        return True
