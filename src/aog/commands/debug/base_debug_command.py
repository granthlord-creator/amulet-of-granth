"""
Classes or Structs:
    BaseDebugCommand: Abstract free command that only works in a debug arena world.

Purpose:
    This module is the common parent of every debug arena cheat.
    Cheats change the world, so they must be recorded and undone like any other action.
    Refusing them outside the arena keeps a tampered save from using them in a real run.

Description:
    BaseDebugCommand extends BaseCommand as a free command that never advances time.
    Its _apply is a Template Method that refuses when World.debug is None and then calls _cheat.
    Timeline rewind restores the snapshot before the previous timed turn, undoing cheats after it.
"""

from __future__ import annotations

from abc import abstractmethod

from aog.commands.base_command import BaseCommand
from aog.core.base_event import BaseEvent
from aog.ecs.world import World
from aog.systems.game_rules import GameRules

DEBUG_TAG_PREFIX = "debug_"


class BaseDebugCommand(BaseCommand):
    takes_time = False
    advances_world = False

    def _apply(self, world: World, rules: GameRules, events: list[BaseEvent]) -> int | None:
        if world.debug is None:
            return None
        return 0 if self._cheat(world, rules, events) else None

    @abstractmethod
    def _cheat(self, world: World, rules: GameRules, events: list[BaseEvent]) -> bool:
        """Change the arena world; False when the cheat does not apply."""
