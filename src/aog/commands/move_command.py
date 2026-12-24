"""
Classes or Structs:
    MoveCommand: Steps one tile in a direction, or attacks whatever stands there.

Purpose:
    This module handles the most common action in the game.
    Walking into a monster attacks it, so moving and fighting share one command.
    Arriving on items or stairs prints a hint about what you can do there.

Description:
    MoveCommand implements BaseCommand for a one-tile offset in any of eight directions.
    An occupied target tile triggers the CombatSystem and costs the attack time instead of the move
    time.
    Walls and out-of-bounds tiles make the command invalid so no time passes.
"""

from __future__ import annotations

from aog.commands.base_command import BaseCommand, Record
from aog.core.base_event import BaseEvent
from aog.ecs.world import World
from aog.events.entity_moved_event import EntityMovedEvent
from aog.systems.game_rules import GameRules
from aog.world.tile_type import TileType


class MoveCommand(BaseCommand):
    def __init__(self, dx: int, dy: int) -> None:
        super().__init__()
        self.dx, self.dy = int(dx), int(dy)

    def to_record(self) -> Record:
        return ["move", self.dx, self.dy]

    def _apply(self, world: World, rules: GameRules, events: list[BaseEvent]) -> int | None:
        if max(abs(self.dx), abs(self.dy)) != 1:
            return None
        player = world.player
        position = player.position
        tx, ty = position.x + self.dx, position.y + self.dy
        if not world.game_map.in_bounds(tx, ty):
            return None
        target = world.blocker_at(tx, ty)
        if target is not None:
            rules.combat.player_attack(world, player, target, events)
            return rules.stats.attack_time(player)
        if not world.game_map.walkable[tx, ty]:
            kicked = rules.braziers.kick(world, player, (tx, ty), events)
            return rules.stats.move_time(player) if kicked else None
        cost = rules.stats.move_time(player)
        events.append(EntityMovedEvent(player.eid, position.x, position.y))
        position.move_to(tx, ty)
        self._describe_tile(world, rules, tx, ty)
        return cost

    @staticmethod
    def _describe_tile(world: World, rules: GameRules, x: int, y: int) -> None:
        tile = world.game_map.tile_at(x, y)
        if (x, y) in world.floor_items:
            name = rules.naming.name(world, world.floor_items[(x, y)])
            world.log(f"You see a {name} here.")
        elif tile == TileType.STAIRS_DOWN:
            world.log("Stairs lead down.")
        elif tile == TileType.STAIRS_UP:
            world.log("Stairs lead up.")
