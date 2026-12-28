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
from typing import Any

import numpy as np
import pygame

from aog.rendering.constants import DEEP_WALL, TILE
from aog.rendering.sprites.border_painter import BorderPainter
from aog.rendering.sprites.contact_shadow_painter import ContactShadowPainter
from aog.rendering.sprites.floor_painter import FloorPainter
from aog.rendering.sprites.sprite_atlas import SpriteAtlas
from aog.world.game_map import GameMap
from aog.world.prop_type import PropType
from aog.world.tile_type import TileType

WALL_LOOKS = 4
STANDING = (TileType.OBSTACLE, TileType.FURNITURE)
Painter = Callable[[int, Any], pygame.Surface]


class MapSurfaceBuilder:
    def __init__(self, atlas: SpriteAtlas) -> None:
        self._atlas = atlas
        self._shadows = ContactShadowPainter()

    def build(self, game_map: GameMap) -> pygame.Surface:
        surface = pygame.Surface((game_map.width * TILE, game_map.height * TILE))
        surface.fill(DEEP_WALL)
        cache: dict[tuple, pygame.Surface | None] = {}
        for x in range(game_map.width):
            for y in range(game_map.height):
                found = self._tile(game_map, x, y)
                if found is None:
                    continue
                painter, biome, look = found
                key = (painter.__name__, biome, look)
                if key not in cache:
                    cache[key] = painter(biome, look)
                surface.blit(cache[key], (x * TILE, y * TILE))
                kind, variant = int(game_map.tiles[x, y]), int(game_map.variant[x, y])
                self._blit_decor(surface, cache, int(game_map.decor[x, y]), kind, variant, x, y)
        BorderPainter.paint(surface, game_map, self._atlas.tiles)
        self._shadows.paint(surface, game_map.tiles)
        self._paint_props(surface, game_map)
        return surface

    def _tile(
        self, game_map: GameMap, x: int, y: int
    ) -> tuple[Painter, int, int | str] | None:
        """Which painter draws this tile and with what look; None deep inside the rock."""
        tiles, kind = self._atlas.tiles, int(game_map.tiles[x, y])
        biome = int(game_map.biome[x, y])
        if kind == TileType.WALL:
            near = game_map.tiles[max(0, x - 1) : x + 2, max(0, y - 1) : y + 2]
            if not np.any(near != TileType.WALL):
                return None
            if self._is_open(game_map, x, y + 1):
                return tiles.wall_face, biome, (x + y) % WALL_LOOKS
            sides = (("n", 0, -1), ("e", 1, 0), ("w", -1, 0))
            is_open = self._is_open
            opened = "".join(s for s, dx, dy in sides if is_open(game_map, x + dx, y + dy))
            return tiles.wall_top, biome, opened
        if kind == TileType.OBSTACLE and not game_map.prop[x, y]:
            return tiles.obstacle, biome, FloorPainter.pick(x, y)
        if kind == TileType.STAIRS_DOWN:
            return tiles.stairs_down, biome, 0
        if kind == TileType.STAIRS_UP:
            return tiles.stairs_up, biome, 0
        return tiles.floor, biome, FloorPainter.pick(x, y)

    def _paint_props(self, surface: pygame.Surface, game_map: GameMap) -> None:
        """Furniture stands on the finished floor; coffins that open are drawn every frame."""
        props, stairs = self._atlas.props, game_map.stairs_down
        for y, x in np.argwhere(game_map.prop.T > 0).tolist():
            kind = int(game_map.prop[x, y])
            if game_map.tiles[x, y] not in STANDING or kind == PropType.COFFIN:
                continue
            turned = kind == PropType.PEW_MOURNER and stairs is not None and stairs[0] < x
            art = props.prop(kind, turned)
            surface.blit(art, props.corner(art, x * TILE, y * TILE))

    @staticmethod
    def _is_open(game_map: GameMap, x: int, y: int) -> bool:
        return game_map.in_bounds(x, y) and game_map.tiles[x, y] != TileType.WALL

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
