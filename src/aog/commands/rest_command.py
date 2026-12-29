"""
Classes or Structs:
    RestCommand: Spends one turn and one Dream Sand to recover all health and mana.

Purpose:
    This module makes resting a normal turn of the run.
    It can be saved, replayed and rewound like any other action.
    Rewinding a rest also gives its Dream Sand back, because the rest never happened.

Description:
    RestCommand implements BaseCommand and asks RestSystem whether resting is allowed.
    Its dream_cost tells the Timeline what to charge, since Sands are not part of the world.
    The turn costs the player's move time, the same as waiting.
"""

from __future__ import annotations

from typing import ClassVar

from aog.commands.base_command import BaseCommand, Record
from aog.core.base_event import BaseEvent
from aog.ecs.world import World
from aog.systems.constants import REST_DREAMS
from aog.systems.game_rules import GameRules


class RestCommand(BaseCommand):
    dream_cost: ClassVar[int] = REST_DREAMS

    def to_record(self) -> Record:
        return ["rest"]

    def _apply(self, world: World, rules: GameRules, events: list[BaseEvent]) -> int | None:
        if rules.rests.refusal(world) is not None:
            return None
        rules.rests.recover(world, events)
        return rules.stats.move_time(world.player)
