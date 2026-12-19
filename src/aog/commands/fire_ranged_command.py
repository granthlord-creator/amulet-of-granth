"""
Classes or Structs:
    FireRangedCommand: Shoots the equipped bow or crossbow at a chosen tile.

Purpose:
    This module turns an aimed shot into a replayable action.
    Saving only the target tile is enough, because the gear and ammo are part of the world.
    A shot that cannot be taken makes the command invalid so no time passes.

Description:
    FireRangedCommand implements BaseCommand and delegates every rule to the RangedSystem.
    The ranged system launches the projectiles and spends the ammunition.
    It returns the shot's time cost, which the base command uses to advance time.
"""

from __future__ import annotations

from aog.commands.base_command import BaseCommand, Record
from aog.core.base_event import BaseEvent
from aog.ecs.world import World
from aog.systems.game_rules import GameRules


class FireRangedCommand(BaseCommand):
    def __init__(self, x: int, y: int) -> None:
        super().__init__()
        self.x = int(x)
        self.y = int(y)

    def to_record(self) -> Record:
        return ["fire", self.x, self.y]

    def _apply(self, world: World, rules: GameRules, events: list[BaseEvent]) -> int | None:
        return rules.ranged.fire(world, world.player, (self.x, self.y), events)
