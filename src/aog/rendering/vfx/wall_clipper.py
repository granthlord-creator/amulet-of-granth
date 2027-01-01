"""
Classes or Structs:
    WallClipper: Cuts pictures of effects where walls and pillars would stop them.

Purpose:
    Blood and blasts are drawn as whole pictures that know nothing about the map.
    Without a cut they would lie on top of walls and leak into the next room.
    This class keeps them on the floor they can reach and behind the pillars.

Description:
    WallClipper asks BlastArea which tiles under a picture connect to where the effect began.
    Air pictures may also cover the face of a wall behind them, and pillars are cut out by outline.
    Finished cuts are kept in a small cache, which is thrown away when the floor changes.
"""

from __future__ import annotations

from collections import OrderedDict
from collections.abc import Iterable, Iterator

import pygame

from aog.core.types import Point
from aog.effects.vfx.constants import OVER
from aog.rendering.constants import TILE
from aog.rendering.sprites.tile_painter import TilePainter
from aog.world.blast_area import BlastArea
from aog.world.game_map import GameMap
from aog.world.tile_type import TileType

CACHE_SIZE = 300
CLEAR = (0, 0, 0, 0)
Tiles = frozenset[Point]
CutKey = tuple[int, Point, Tiles, Tiles, bool, bool]


class WallClipper:
    def __init__(self, tiles: TilePainter) -> None:
        self._tiles = tiles
        self._map: GameMap | None = None
        # The source picture is kept beside its cut, so its id cannot be used again.
        self._cuts: OrderedDict[CutKey, tuple[pygame.Surface, pygame.Surface]] = OrderedDict()
        self._outlines: dict[int, pygame.Surface] = {}

    def blit(
        self,
        screen: pygame.Surface,
        game_map: GameMap,
        image: pygame.Surface,
        corner: tuple[float, float],
        sources: Iterable[Point],
        layer: str,
        offset: tuple[int, int],
        *,
        hidden: Tiles = frozenset(),
        falling: bool = False,
        alpha: int = 255,
    ) -> None:
        """Draw a picture whose top left corner is given in map pixels."""
        game_map = game_map.ground  # An anvil must not hide its own picture.
        at = (int(corner[0]), int(corner[1]))
        key = (id(image), at, frozenset(sources), hidden, layer == OVER, falling)
        cut = self._cut(game_map, image, key)
        cut.set_alpha(alpha)
        screen.blit(cut, (at[0] + offset[0], at[1] + offset[1]))
        cut.set_alpha(255)

    def _cut(self, game_map: GameMap, image: pygame.Surface, key: CutKey) -> pygame.Surface:
        if game_map is not self._map:
            self._map = game_map
            self._cuts.clear()
        found = self._cuts.get(key)
        if found is None:
            found = self._cuts[key] = (image, self._make(game_map, image, key))
            if len(self._cuts) > CACHE_SIZE:
                self._cuts.popitem(last=False)
        else:
            self._cuts.move_to_end(key)
        return found[1]

    def _make(self, game_map: GameMap, image: pygame.Surface, key: CutKey) -> pygame.Surface:
        _, (left, top), sources, hidden, over, falling = key
        width, height = image.get_size()
        under = [
            (x, y)
            for x in range(left // TILE, (left + width - 1) // TILE + 1)
            for y in range(top // TILE, (top + height - 1) // TILE + 1)
        ]
        if not hidden and all(BlastArea.is_open(game_map, tile) for tile in under):
            return image
        shown = BlastArea.reached(game_map, under, self._sources(game_map, sources))
        pillars = {tile for tile in under if self._is_pillar(game_map, tile)}
        shown |= {tile for tile in pillars if any(n in shown for n in BlastArea.around(tile))}
        if over:
            shown |= {(x, y) for x, y in under if (x, y + 1) in shown}
        shown -= hidden
        if falling:
            # What falls from the sky is seen in front of everything above its goal.
            column = {(x, y) for x, y in under for sx, sy in sources if x == sx and y < sy}
            shown |= column
            pillars -= column
        cut = image.copy()
        for x, y in under:
            spot = (x * TILE - left, y * TILE - top)
            if (x, y) not in shown:
                cut.fill(CLEAR, (*spot, TILE, TILE))
            elif (x, y) in pillars:
                outline = self._outline(int(game_map.biome[x, y]))
                cut.blit(outline, spot, special_flags=pygame.BLEND_RGBA_SUB)
        return cut

    @staticmethod
    def _sources(game_map: GameMap, sources: Iterable[Point]) -> Iterator[Point]:
        for source in sources:
            if BlastArea.is_open(game_map, source):
                yield source
            else:
                # A creature that is knocked back may lean into a wall for a moment.
                yield from BlastArea.around(source)

    @staticmethod
    def _is_pillar(game_map: GameMap, tile: Point) -> bool:
        return game_map.in_bounds(*tile) and game_map.tiles[tile] == TileType.OBSTACLE

    def _outline(self, biome: int) -> pygame.Surface:
        """The shape of a pillar, tree or crystal as pure alpha that can be subtracted."""
        if biome not in self._outlines:
            mask = pygame.mask.from_surface(self._tiles.fixture(biome))
            self._outlines[biome] = mask.to_surface(
                pygame.Surface((TILE, TILE), pygame.SRCALPHA),
                setcolor=(0, 0, 0, 255),
                unsetcolor=CLEAR,
            )
        return self._outlines[biome]
