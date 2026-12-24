"""
Classes or Structs:
    MapSurfaceBuilder: Paints a whole floor into one big surface.

Purpose:
    This module draws the static parts of a floor only once.
    Walls, floors, obstacles, stairs and decor never change while you stand on a floor.
    Blitting one prepared surface each frame is far faster than drawing every tile.

Description:
    MapSurfaceBuilder asks the SpriteAtlas painters for each tile kind and caches them per build.
    Buried walls are skipped, and a ContactShadowPainter darkens the floor at the foot of others.
    It runs on the main thread when the player arrives on a floor.
"""

from __future__ import annotations

from collections.abc import Callable

import numpy as np
import pygame

from aog.rendering.constants import DEEP_WALL, TILE
from aog.rendering.sprites.contact_shadow_painter import ContactShadowPainter
from aog.rendering.sprites.sprite_atlas import SpriteAtlas
from aog.world.game_map import GameMap
from aog.world.tile_type import TileType

Painter = Callable[[int, int], pygame.Surface]


class MapSurfaceBuilder:
    def __init__(self, atlas: SpriteAtlas) -> None:
        self._atlas = atlas
        self._shadows = ContactShadowPainter()

    def build(self, game_map: GameMap) -> pygame.Surface:
        tiles = self._atlas.tiles
        surface = pygame.Surface((game_map.width * TILE, game_map.height * TILE))
        surface.fill(DEEP_WALL)
        cache: dict[tuple[str, int, int], pygame.Surface | None] = {}
        for x in range(game_map.width):
            for y in range(game_map.height):
                kind = int(game_map.tiles[x, y])
                biome, variant = int(game_map.biome[x, y]), int(game_map.variant[x, y])
                painter: Painter
                if kind == TileType.WALL:
                    near = game_map.tiles[max(0, x - 1) : x + 2, max(0, y - 1) : y + 2]
                    if not np.any(near != TileType.WALL):
                        continue
                    key, painter = ("w", biome, variant % 2), tiles.wall
                elif kind == TileType.OBSTACLE:
                    key, painter = ("o", biome, variant), tiles.obstacle
                elif kind == TileType.STAIRS_DOWN:
                    key, painter = ("s", biome, variant), tiles.stairs_down
                elif kind == TileType.STAIRS_UP:
                    key, painter = ("u", biome, variant), tiles.stairs_up
                else:
                    key, painter = ("f", biome, variant), tiles.floor
                if key not in cache:
                    cache[key] = painter(key[1], key[2])
                surface.blit(cache[key], (x * TILE, y * TILE))
                self._blit_decor(surface, cache, int(game_map.decor[x, y]), kind, variant, x, y)
        self._shadows.paint(surface, game_map.tiles)
        return surface

    def _blit_decor(
        self,
        surface: pygame.Surface,
        cache: dict,
        decor: int,
        kind: int,
        variant: int,
        x: int,
        y: int,
    ) -> None:
        if not decor or kind != TileType.FLOOR:
            return
        key = ("d", decor, variant)
        if key not in cache:
            cache[key] = self._atlas.decor.paint(decor, variant)
        if cache[key] is not None:
            surface.blit(cache[key], (x * TILE, y * TILE))
