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

from typing import ClassVar

from aog.commands.base_command import BaseCommand, Record
from aog.content import modifier_keys as mk
from aog.core.base_event import BaseEvent
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.events.entity_moved_event import EntityMovedEvent
from aog.systems.constants import MOMENTUM_STEPS
from aog.systems.game_rules import GameRules
from aog.systems.gear_traits.pace_traits import PaceTraits
from aog.systems.gear_traits.wide_swing import WideSwing
from aog.systems.remains.remains_rules import RemainsRules
from aog.world.tile_type import TileType


class MoveCommand(BaseCommand):
    keeps_running: ClassVar[bool] = True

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
            free = PaceTraits.free_hit(player)
            speed = self._run_up(world, rules, player, target)
            WideSwing.strike(rules.combat, world, player, target, events, speed)
            return 0 if free else rules.stats.attack_time(player)
        if not world.game_map.walkable[tx, ty]:
            used = rules.braziers.kick(world, player, (tx, ty), events)
            used = used or rules.coffins.open(world, (tx, ty), events)
            used = used or rules.court.strike(world, (tx, ty), events)
            return rules.stats.move_time(player) if used else None
        if RemainsRules.smash(world, (tx, ty), events):
            return rules.stats.attack_time(player)
        if "rooted" in player.status.buffs:
            return None
        cost = 0 if PaceTraits.free_step(player) else rules.stats.move_time(player)
        if player.craft is not None:
            player.craft.run(self.dx, self.dy)
        events.append(EntityMovedEvent(player.eid, position.x, position.y))
        position.move_to(tx, ty)
        self._describe_tile(world, rules, tx, ty)
        return cost

    def _run_up(self, world: World, rules: GameRules, player: Entity, target: Entity) -> float:
        """How much harder a Minotaur hits after running straight at the enemy."""
        craft = player.craft
        if craft is None:
            return 1.0
        straight = (self.dx, self.dy) == (craft.run_dx, craft.run_dy)
        ready = straight and craft.run_length >= MOMENTUM_STEPS
        craft.stop_running()
        bonus = rules.modifiers.of(player).get(mk.MOMENTUM)
        if not ready or not bonus:
            return 1.0
        world.log(f"You crash into the {target.name} horns first!")
        return 1 + bonus / 100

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
