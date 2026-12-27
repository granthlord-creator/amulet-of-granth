"""
Classes or Structs:
    DebugFlagCommand: Turns one debug switch, god mode or frozen AI, on or off.

Purpose:
    This module flips the cheat switches stored in the arena world's DebugFlags.
    God mode keeps the player alive and frozen AI stops monsters from acting.
    Recording the switch keeps rewinds and future peeks in step with what the tester sees.

Description:
    DebugFlagCommand is a BaseDebugCommand recorded as debug_flag with a flag name and 0 or 1.
    Unknown flag names are refused so a typo cannot pass as a recorded action.
    The flags live on World.debug, which only arena worlds carry.
"""

from __future__ import annotations

from aog.commands.base_command import Record
from aog.commands.debug.base_debug_command import BaseDebugCommand
from aog.core.base_event import BaseEvent
from aog.ecs.world import World
from aog.systems.game_rules import GameRules

GOD_MODE = "god"
FROZEN_AI = "freeze"
FLAG_FIELDS: dict[str, str] = {GOD_MODE: "god_mode", FROZEN_AI: "frozen_ai"}


class DebugFlagCommand(BaseDebugCommand):
    def __init__(self, flag: str, on: int) -> None:
        super().__init__()
        self.flag, self.on = str(flag), int(bool(int(on)))

    def to_record(self) -> Record:
        return ["debug_flag", self.flag, self.on]

    def _cheat(self, world: World, rules: GameRules, events: list[BaseEvent]) -> bool:
        field_name = FLAG_FIELDS.get(self.flag)
        if field_name is None or world.debug is None:
            return False
        setattr(world.debug, field_name, bool(self.on))
        world.log(f"[debug] {field_name.replace('_', ' ')}: {'on' if self.on else 'off'}.")
        return True
