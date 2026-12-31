"""
Classes or Structs:
    TakeStairsCommand: Climbs or descends the stairs the player stands on.

Purpose:
    This module moves the player between floors.
    Down stairs lead one floor deeper and up stairs lead back to a persistent floor above.
    Monsters do not get to act on the floor you are leaving.

Description:
    TakeStairsCommand implements BaseCommand but does not advance world time through the TimeSystem.
    It adds the move cost to the clock itself and asks the FloorSystem to switch floors.
    A FloorChangedEvent tells the timeline whether this was a first visit, which refills the sands.
"""

from __future__ import annotations

from aog.commands.base_command import BaseCommand, Record
from aog.core.base_event import BaseEvent
from aog.ecs.world import World
from aog.events.floor_changed_event import FloorChangedEvent
from aog.systems.bosses.boss_rules import BossRules
from aog.systems.faith.constants import FLEE
from aog.systems.faith.foe_watch import FoeWatch
from aog.systems.game_rules import GameRules
from aog.world.tile_type import TileType


class TakeStairsCommand(BaseCommand):
    advances_world = False

    def to_record(self) -> Record:
        return ["stairs"]

    def deed(self, world: World, rules: GameRules) -> str:
        return FLEE if FoeWatch.after(world) else ""

    def _apply(self, world: World, rules: GameRules, events: list[BaseEvent]) -> int | None:
        player = world.player
        tile = world.game_map.tile_at(*player.position.point)
        if tile == TileType.STAIRS_DOWN:
            if any(BossRules.is_boss(monster) for monster in world.monsters()):
                world.log("The way down is sealed while its ruler lives.")
                return None
            target, from_below = world.floor + 1, False
        elif tile == TileType.STAIRS_UP:
            target, from_below = world.floor - 1, True
        else:
            return None
        cost = rules.stats.move_time(player)
        world.time += cost
        rules.faith.leave(world, not from_below, events)
        first = rules.floors.enter(world, target, arriving_from_below=from_below)
        events.append(FloorChangedEvent(world.floor, first))
        return cost
