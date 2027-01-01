"""
Classes or Structs:
    TempleBuilder: Builds the one and only Polytheistic Temple.

Purpose:
    This module builds the hall in which all the gods meet.
    It has no monsters, no loot and no gold, because nobody fights here.
    The only way out is the portal through which the hero came.

Description:
    TempleBuilder is a small Builder that carves the TemplePlan out of solid rock.
    Statues, columns and the pool block the way but never the view.
    The portal remembers the floor it came from, so it always leads back there.
"""

from __future__ import annotations

from aog.content.content_registry import ContentRegistry
from aog.content.places import TEMPLE_BIOME, TEMPLE_NAME
from aog.core.types import Point
from aog.ecs.floor_state import FloorState
from aog.world.game_map import GameMap
from aog.world.generators.temple_plan import (
    HALL,
    HEIGHT,
    PORCH,
    WIDTH,
    Niche,
    TemplePlan,
)
from aog.world.generators.temple_plan import POOL as POOL_REACH
from aog.world.tile_type import TileType

NICHE_REACH = ((-2, -1), (2, 1))


class TempleBuilder:
    def __init__(self, content: ContentRegistry) -> None:
        self._content = content

    def build(self, origin: int) -> FloorState:
        """The hall, with a portal back to the floor that the hero comes from."""
        game_map = GameMap(WIDTH, HEIGHT)
        game_map.layout = TEMPLE_BIOME
        game_map.biome[:] = self._content.biome_index(TEMPLE_BIOME)
        niches = [n for n in TemplePlan.niches() if n.god in self._content.gods]
        self._carve(game_map, niches)
        game_map.start = TemplePlan.portal()
        game_map.finalize()
        altars = {niche.altar: niche.god for niche in niches}
        return FloorState(
            game_map, TEMPLE_NAME, altars=altars, portals={game_map.start: origin}
        )

    @classmethod
    def _carve(cls, game_map: GameMap, niches: list[Niche]) -> None:
        for x in range(1, WIDTH - 1):
            for y in range(1, HEIGHT - 1):
                if TemplePlan.within(x, y, HALL):
                    game_map.tiles[x, y] = TileType.FLOOR
        cls._room(game_map, TemplePlan.at((0, 0)), PORCH)
        for niche in niches:
            cls._room(game_map, niche.altar, NICHE_REACH)
            for spot in (niche.statue, *niche.keepsakes):
                game_map.tiles[spot] = TileType.FURNITURE
        for spot in TemplePlan.columns():
            game_map.tiles[spot] = TileType.FURNITURE
        for x in range(WIDTH):
            for y in range(HEIGHT):
                if TemplePlan.within(x, y, POOL_REACH):
                    game_map.tiles[x, y] = TileType.FURNITURE

    @staticmethod
    def _room(game_map: GameMap, spot: Point, reach: tuple[Point, Point]) -> None:
        (left, top), (right, bottom) = reach
        x, y = spot
        game_map.tiles[x + left : x + right + 1, y + top : y + bottom + 1] = TileType.FLOOR
