"""
Classes or Structs:
    Anvil: Stands an anvil on the floor and takes it away again.

Purpose:
    This module lets Gorrum's anvil block the way and every shot.
    It also tells when an enemy is caught between the hero and the anvil.
    Monsters, arrows and spells need no rule of their own for it.

Description:
    Anvil gives the world a copy of its map in which the tile is closed.
    The true map stays untouched, because every snapshot shares it.
    The zone of the ability remembers where the anvil stands and when it goes.
"""

from __future__ import annotations

from aog.core.types import Point
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.systems.faith.constants import ANVIL, ANVIL_PCT
from aog.world.line_of_fire import LineOfFire

FAR = 30


class Anvil:
    @staticmethod
    def spots(world: World) -> tuple[Point, ...]:
        return tuple(z.tiles[0] for z in world.zones if z.effect_key == ANVIL and z.tiles)

    @classmethod
    def settle(cls, world: World) -> None:
        """Make the map agree with the anvils that stand on it."""
        world.game_map = world.game_map.ground.closed_at(cls.spots(world))

    @classmethod
    def pct(cls, world: World, striker: Entity, target: Entity) -> int:
        """Extra damage in percent for an enemy between the hero and the anvil."""
        here, there = striker.position.point, target.position.point
        for spot in cls.spots(world):
            path = LineOfFire.trace(world.game_map.ground, here, spot, FAR)
            if there in LineOfFire.until(path, spot):
                return ANVIL_PCT
        return 0
