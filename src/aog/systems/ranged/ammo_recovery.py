"""
Classes or Structs:
    AmmoRecovery: Leaves a spent arrow or bolt on the floor where it landed, by chance.

Purpose:
    This module makes ammunition finite but recoverable, as the owner asked.
    After a fight the player can walk over and gather some of the arrows that were shot.
    Burning or exploding ammunition is destroyed and never comes back.

Description:
    AmmoRecovery rolls the ammunition's recover percentage on the world's seeded generator.
    A recovered missile merges into a matching stack on the tile or lands on a free neighbour.
    Floor stacks are plain item keys with a count, so they save and rewind like any loot.
"""

from __future__ import annotations

from aog.content.content_registry import ContentRegistry
from aog.core.types import Point
from aog.ecs.world import World
from aog.systems.item_stacks import ItemStacks

NEIGHBOURS: tuple[Point, ...] = tuple(
    (dx, dy) for dy in (-1, 0, 1) for dx in (-1, 0, 1) if (dx, dy) != (0, 0)
)


class AmmoRecovery:
    def __init__(self, content: ContentRegistry, stacks: ItemStacks) -> None:
        self._content = content
        self._stacks = stacks

    def roll(
        self, world: World, ammo_key: str, point: Point, sure: bool = False, times: int = 1
    ) -> bool:
        """Maybe leave one missile at point; a sure one only fails if it burned up."""
        chance = min(100, self._content.item(ammo_key).recover * times)
        if chance > 0 and sure:
            return self.drop(world, ammo_key, point)
        if chance <= 0 or world.rng.random() * 100 >= chance:
            return False
        return self.drop(world, ammo_key, point)

    def drop(self, world: World, ammo_key: str, point: Point) -> bool:
        single = self._stacks.with_count(ammo_key, 1)
        assert single is not None
        x, y = point
        for dx, dy in ((0, 0), *NEIGHBOURS):
            tile = (x + dx, y + dy)
            if not self._open(world, tile):
                continue
            here = world.floor_items.get(tile)
            if here is None:
                world.floor_items[tile] = single
                return True
            if self._stacks.same_kind(here, single):
                world.floor_items[tile] = self._stacks.merge(here, single)[0]
                return True
        return False

    @staticmethod
    def _open(world: World, tile: Point) -> bool:
        game_map = world.game_map
        return (
            game_map.in_bounds(*tile)
            and bool(game_map.walkable[tile])
            and not game_map.is_stairs(*tile)
        )
