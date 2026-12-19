"""
Classes or Structs:
    DebugSpawnRingCommand: Spawns several monsters of one kind in a ring around the player.

Purpose:
    This module sets up crowd tests such as area spells and chain lightning in one click.
    The ring keeps every monster at the same distance from the player.
    Blocked ring tiles are skipped so the command never fails halfway.

Description:
    DebugSpawnRingCommand is a BaseDebugCommand recorded as debug_ring with kind, count and radius.
    Tiles are taken evenly by angle on a Chebyshev ring, so the layout is deterministic.
    Each placement reuses DebugSpawnCommand so spawning rules live in one place.
"""

from __future__ import annotations

import math

from aog.commands.base_command import Record
from aog.commands.debug.base_debug_command import BaseDebugCommand
from aog.commands.debug.debug_spawn_command import DebugSpawnCommand
from aog.core.base_event import BaseEvent
from aog.core.types import Point
from aog.ecs.world import World
from aog.systems.game_rules import GameRules


class DebugSpawnRingCommand(BaseDebugCommand):
    def __init__(self, kind: str, count: int, radius: int = 3, depth: int = 1) -> None:
        super().__init__()
        self.kind, self.count = str(kind), max(1, int(count))
        self.radius, self.depth = max(1, int(radius)), max(1, int(depth))

    def to_record(self) -> Record:
        return ["debug_ring", self.kind, self.count, self.radius, self.depth]

    def _cheat(self, world: World, rules: GameRules, events: list[BaseEvent]) -> bool:
        placed = 0
        for tile in self.ring_tiles(world.player.position.point, self.radius, self.count):
            if DebugSpawnCommand.place(world, rules, self.kind, tile, self.depth):
                placed += 1
        return placed > 0

    @staticmethod
    def ring_tiles(center: Point, radius: int, count: int) -> list[Point]:
        cx, cy = center
        tiles: list[Point] = []
        for i in range(count):
            angle = 2 * math.pi * i / count
            dx, dy = math.cos(angle), math.sin(angle)
            scale = radius / max(abs(dx), abs(dy))
            tile = (cx + round(dx * scale), cy + round(dy * scale))
            if tile not in tiles:
                tiles.append(tile)
        return tiles
