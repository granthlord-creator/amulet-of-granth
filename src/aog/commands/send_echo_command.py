"""
Classes or Structs:
    SendEchoCommand: Tells the waiting Echo which tile to use.

Purpose:
    This module turns a click after a rewind into an order for the Echo.
    A Rogue sends the Echo away, and a Monk with Open Palm says where enemies are kicked.
    It takes no time, because the Echo only appears with the player's next action.

Description:
    SendEchoCommand is a Command that stores the tile in the world until EchoSystem uses it.
    The class Echo judges the tile, so an order it can't follow is refused.
    Rewinding further goes back to a world without the order, and the player is asked again.
"""

from __future__ import annotations

from aog.commands.base_command import BaseCommand, Record
from aog.core.base_event import BaseEvent
from aog.ecs.world import World
from aog.systems.game_rules import GameRules


class SendEchoCommand(BaseCommand):
    takes_time = False

    def __init__(self, x: int, y: int) -> None:
        super().__init__()
        self.tile = int(x), int(y)

    def to_record(self) -> Record:
        return ["send_echo", *self.tile]

    def _apply(self, world: World, rules: GameRules, events: list[BaseEvent]) -> int | None:
        kind = rules.echoes.kind_of(world)
        if not kind.question(world) or not kind.look(world, self.tile).valid:
            return None
        world.echo_aim = self.tile
        return 0
