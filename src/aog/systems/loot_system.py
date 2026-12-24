"""
Classes or Structs:
    LootSystem: Places items on the floor of the current level.

Purpose:
    This module puts dropped items somewhere sensible on the map.
    Monster drops and items you drop must land on free floor near the spot.
    Stairs are never covered so they stay easy to see and use.

Description:
    LootSystem searches rings of growing radius around a point for a free floor tile.
    It writes the item key into the world's floor item dictionary.
    Random item choice is delegated to the injected LootFactory.
"""

from __future__ import annotations

from aog.content.content_registry import ContentRegistry
from aog.core.types import Point
from aog.ecs.base_system import BaseSystem
from aog.ecs.world import World
from aog.factories.loot_factory import LootFactory


class LootSystem(BaseSystem):
    def __init__(self, content: ContentRegistry, factory: LootFactory) -> None:
        super().__init__(content)
        self.factory = factory

    def leave(self, world: World, point: Point, key: str) -> bool:
        """The hero puts an item down on purpose, so nothing picks it up again by itself."""
        spot = self.drop_near(world, *point, key)
        if spot is None:
            return False
        world.left_behind.add((world.floor, spot))
        return True

    def drop_near(
        self, world: World, x: int, y: int, key: str, reach: int = 2
    ) -> Point | None:
        """Put an item on the nearest free tile and return that tile."""
        game_map = world.game_map
        for radius in range(0, reach + 1):
            for dy in range(-radius, radius + 1):
                for dx in range(-radius, radius + 1):
                    tx, ty = x + dx, y + dy
                    if (
                        game_map.in_bounds(tx, ty)
                        and game_map.walkable[tx, ty]
                        and (tx, ty) not in world.floor_items
                        and not game_map.is_stairs(tx, ty)
                    ):
                        world.floor_items[(tx, ty)] = key
                        return tx, ty
        return None
