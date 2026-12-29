"""
Classes or Structs:
    PrayCommand: Joins the god whose altar the hero stands on.

Purpose:
    This module turns joining a god into a replayable action.
    Praying takes a turn, and rewinding it takes the promise back.
    It is refused away from an altar and to a god the hero already follows.

Description:
    PrayCommand implements BaseCommand and hands the work to the FaithSystem.
    The god's key is part of the record, so a changed floor can't join the wrong god.
    Time passes as for one step.
"""

from __future__ import annotations

from aog.commands.base_command import BaseCommand, Record
from aog.core.base_event import BaseEvent
from aog.ecs.world import World
from aog.systems.game_rules import GameRules


class PrayCommand(BaseCommand):
    def __init__(self, god_key: str) -> None:
        super().__init__()
        self.god_key = str(god_key)

    def to_record(self) -> Record:
        return ["pray", self.god_key]

    def _apply(self, world: World, rules: GameRules, events: list[BaseEvent]) -> int | None:
        god = rules.faith.altar_here(world)
        if god is None or god.key != self.god_key or not rules.faith.join(world, god, events):
            return None
        return rules.stats.move_time(world.player)
