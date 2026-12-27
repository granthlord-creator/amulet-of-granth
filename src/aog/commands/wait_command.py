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

from typing import ClassVar

from aog.commands.base_command import BaseCommand, Record
from aog.content import modifier_keys as mk
from aog.core.base_event import BaseEvent
from aog.ecs.world import World
from aog.events.player_waited_event import PlayerWaitedEvent
from aog.systems.game_rules import GameRules
from aog.systems.gear_traits.constants import IMPATIENT
from aog.systems.trinkets.constants import DUG_IN


class WaitCommand(BaseCommand):
    keeps_still: ClassVar[bool] = True

    def to_record(self) -> Record:
        return ["wait"]

    def _apply(self, world: World, rules: GameRules, events: list[BaseEvent]) -> int | None:
        events.append(PlayerWaitedEvent(world.player.eid))
        if rules.modifiers.of(world.player).has(mk.STONE_STANCE):
            world.player.status.buffs["stone_stance"] = 1
        if rules.modifiers.of(world.player).has(mk.BRACED):
            world.player.status.buffs[DUG_IN] = 1
        if rules.modifiers.of(world.player).has(mk.IMPATIENT):
            world.player.status.buffs[IMPATIENT] = 1
        return rules.stats.move_time(world.player)
