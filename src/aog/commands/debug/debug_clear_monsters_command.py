"""
Classes or Structs:
    DebugClearMonstersCommand: Removes every living monster from the arena.

Purpose:
    This module resets the arena between experiments.
    Cleared monsters give no experience and drop no loot.
    The player is left exactly as they were.

Description:
    DebugClearMonstersCommand is a BaseDebugCommand recorded as debug_clear.
    It marks monsters dead without the DeathSystem, so no kill rewards or events are produced.
    Projectiles and ground zones are cleared too, since their targets are gone.
"""

from __future__ import annotations

from aog.commands.base_command import Record
from aog.commands.debug.base_debug_command import BaseDebugCommand
from aog.core.base_event import BaseEvent
from aog.ecs.world import World
from aog.systems.game_rules import GameRules


class DebugClearMonstersCommand(BaseDebugCommand):
    def to_record(self) -> Record:
        return ["debug_clear"]

    def _cheat(self, world: World, rules: GameRules, events: list[BaseEvent]) -> bool:
        for monster in world.monsters():
            monster.health.hp = 0
            monster.alive = False
        world.projectiles.clear()
        world.zones.clear()
        world.log("[debug] The arena is cleared.")
        return True
