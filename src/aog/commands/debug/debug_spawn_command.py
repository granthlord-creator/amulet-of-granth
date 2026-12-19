"""
Classes or Structs:
    DebugSpawnCommand: Puts one monster of a chosen kind on an exact tile.

Purpose:
    This module lets the debug panel spawn any monster where the tester wants it.
    The depth argument scales the monster like a deeper floor would.
    Spawning on a wall or an occupied tile is refused instead of stacking monsters.

Description:
    DebugSpawnCommand is a BaseDebugCommand recorded as debug_spawn with kind, x, y and depth.
    It builds the monster with the shared MonsterFactory and gives it the next free entity id.
    Monster ids only grow, so a replay rebuilds exactly the same entities.
"""

from __future__ import annotations

from aog.commands.base_command import Record
from aog.commands.debug.base_debug_command import BaseDebugCommand
from aog.core.base_event import BaseEvent
from aog.core.types import Point
from aog.ecs.world import World
from aog.systems.game_rules import GameRules


class DebugSpawnCommand(BaseDebugCommand):
    def __init__(self, kind: str, x: int, y: int, depth: int = 1) -> None:
        super().__init__()
        self.kind, self.x, self.y = str(kind), int(x), int(y)
        self.depth = max(1, int(depth))

    def to_record(self) -> Record:
        return ["debug_spawn", self.kind, self.x, self.y, self.depth]

    def _cheat(self, world: World, rules: GameRules, events: list[BaseEvent]) -> bool:
        return self.place(world, rules, self.kind, (self.x, self.y), self.depth)

    @classmethod
    def place(cls, world: World, rules: GameRules, kind: str, tile: Point, depth: int) -> bool:
        """Create the monster on tile; False when the tile or kind is not usable."""
        x, y = tile
        if not cls.can_spawn(world, kind, x, y):
            return False
        eid = max(e.eid for e in world.entities) + 1
        monster = rules.monsters.create(kind, depth, tile, eid)
        world.entities.append(monster)
        world.log(f"[debug] Spawned {monster.name} at {x},{y}.")
        return True

    @staticmethod
    def can_spawn(world: World, kind: str, x: int, y: int) -> bool:
        game_map = world.game_map
        return (
            kind in world.content.monsters
            and game_map.in_bounds(x, y)
            and bool(game_map.walkable[x, y])
            and world.blocker_at(x, y) is None
        )
