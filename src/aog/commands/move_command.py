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
from aog.content.constants import SLEEPING
from aog.content import modifier_keys as mk
from aog.core.base_event import BaseEvent
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.events.entity_moved_event import EntityMovedEvent
from aog.systems.constants import MOMENTUM_STEPS
from aog.systems.faith.constants import SLEEPER_KILL
from aog.systems.faith.duel_rules import DuelRules
from aog.systems.game_rules import GameRules
from aog.systems.gear_traits.pace_traits import PaceTraits
from aog.systems.habits.guard_habits import GuardHabits
from aog.systems.habits.step_habits import StepHabits
from aog.systems.remains.remains_rules import RemainsRules
from aog.world.tile_type import TileType


class MoveCommand(BaseCommand):
    keeps_running: ClassVar[bool] = True

    def __init__(self, dx: int, dy: int) -> None:
        super().__init__()
        self.dx, self.dy = int(dx), int(dy)

    def to_record(self) -> Record:
        return ["move", self.dx, self.dy]

    def warning(self, world: World, rules: GameRules) -> str:
        """A blow against a sleeper may well be their last."""
        x, y = world.player.position.point
        target = world.blocker_at(x + self.dx, y + self.dy)
        if target is None or target.monster is None or target.awareness.aware:
            return ""
        return SLEEPER_KILL if target.monster.pastime.kind == SLEEPING else ""

    def _apply(self, world: World, rules: GameRules, events: list[BaseEvent]) -> int | None:
        if max(abs(self.dx), abs(self.dy)) != 1:
            return None
        player = world.player
        position = player.position
        tx, ty = position.x + self.dx, position.y + self.dy
        if not world.game_map.in_bounds(tx, ty):
            return None
        target = world.blocker_at(tx, ty)
        if target is not None and DuelRules.watches(world, target):
            world.log(f"The {target.name} only watches your duel.")
            return None
        if target is not None:
            speed = self._run_up(world, rules, player, target)
            return self._strike(world, rules, player, target, events, speed)
        distant = rules.habits.in_reach(world, player, (self.dx, self.dy))
        if distant is not None and not DuelRules.watches(world, distant):
            return self._strike(world, rules, player, distant, events, 1.0)
        if not world.game_map.walkable[tx, ty]:
            used = rules.braziers.kick(world, player, (tx, ty), events)
            used = used or rules.coffins.open(world, (tx, ty), events)
            used = used or rules.court.strike(world, (tx, ty), events)
            return rules.stats.move_time(player) if used else None
        if RemainsRules.smash(world, (tx, ty), events):
            return rules.stats.attack_time(player)
        if "rooted" in player.status.buffs:
            return None
        mods, cost = rules.modifiers.of(player), 0
        if not PaceTraits.may_leave(world, player, mods, (tx, ty)):
            world.log("Your shield clings to the enemy and won't let you go.")
            return None
        if not PaceTraits.free_step(player):
            cost = StepHabits.step_time(world, player, mods, rules.stats.move_time(player))
        if player.craft is not None:
            player.craft.run(self.dx, self.dy)
        events.append(EntityMovedEvent(player.eid, position.x, position.y))
        position.move_to(tx, ty)
        self._describe_tile(world, rules, tx, ty)
        return cost

    @staticmethod
    def _strike(
        world: World,
        rules: GameRules,
        player: Entity,
        target: Entity,
        events: list[BaseEvent],
        power: float,
    ) -> int:
        """A normal attack with the weapon in hand; returns the time it takes."""
        riposte = GuardHabits.spend_riposte(player, rules.modifiers.of(player))
        free = riposte or PaceTraits.free_hit(player)
        time = 0 if free else rules.stats.attack_time(player)
        rules.habits.strike(world, player, target, events, power, riposte)
        return time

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
