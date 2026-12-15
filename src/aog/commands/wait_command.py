"""
Classes or Structs:
    WaitCommand: Spends one move's worth of time doing nothing.

Purpose:
    This module lets the player let the world act.
    Waiting is how you let monsters come to you or let poison wear off.
    The future simulator replays waits to show what is about to happen.

Description:
    WaitCommand implements BaseCommand with a cost equal to the player's move time.
    It records a PlayerWaitedEvent so listeners know a turn passed.
    It is always valid while the player is alive.
"""

from __future__ import annotations

from aog.commands.base_command import BaseCommand, Record
from aog.core.base_event import BaseEvent
from aog.ecs.world import World
from aog.events.player_waited_event import PlayerWaitedEvent
from aog.systems.game_rules import GameRules


class WaitCommand(BaseCommand):
    def to_record(self) -> Record:
        return ["wait"]

    def _apply(self, world: World, rules: GameRules, events: list[BaseEvent]) -> int | None:
        events.append(PlayerWaitedEvent(world.player.eid))
        return rules.stats.move_time(world.player)
