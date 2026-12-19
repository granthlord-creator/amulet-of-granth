"""
Classes or Structs:
    DebugSetStatCommand: Sets one of the player's five base attributes.

Purpose:
    This module lets the tester see how strength, vitality, dexterity, intellect and speed matter.
    The value replaces the base attribute before gear and traits are added on top.
    Unknown attribute names are refused.

Description:
    DebugSetStatCommand is a BaseDebugCommand recorded as debug_stat with a stat key and a value.
    Stat keys come from the content constants, so they match every other system.
    Health is clamped afterwards because vitality changes the derived maximum.
"""

from __future__ import annotations

from aog.commands.base_command import Record
from aog.commands.debug.base_debug_command import BaseDebugCommand
from aog.content.constants import STATS
from aog.core.base_event import BaseEvent
from aog.ecs.world import World
from aog.systems.game_rules import GameRules

MIN_STAT = 0
MAX_STAT = 99


class DebugSetStatCommand(BaseDebugCommand):
    def __init__(self, stat: str, value: int) -> None:
        super().__init__()
        self.stat = str(stat)
        self.value = min(max(MIN_STAT, int(value)), MAX_STAT)

    def to_record(self) -> Record:
        return ["debug_stat", self.stat, self.value]

    def _cheat(self, world: World, rules: GameRules, events: list[BaseEvent]) -> bool:
        progression = world.player.progression
        if self.stat not in STATS or progression is None:
            return False
        progression.stats[self.stat] = self.value
        rules.stats.clamp_hp(world.player)
        world.log(f"[debug] {self.stat} set to {self.value}.")
        return True
