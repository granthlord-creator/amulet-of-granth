"""
Classes or Structs:
    None (pytest functions).

Purpose:
    These tests protect the way walls are chosen on the map.
    A wall above open floor shows its bricks, and other walls show their dark top.
    Rock that nobody can reach stays empty.

Description:
    The builder works on a small hand-made room inside solid rock.
    Tiles are compared with the pictures of the painter itself.
    Contact shadows fall on floors only, so walls can be compared exactly.
"""

from __future__ import annotations

import pygame

from aog.rendering.constants import DEEP_WALL, TILE
from aog.rendering.map_surface_builder import WALL_LOOKS, MapSurfaceBuilder
from aog.rendering.sprites.sprite_atlas import SpriteAtlas
from aog.world.tile_type import TileType


def cut(surface: pygame.Surface, x: int, y: int) -> bytes:
    tile = surface.subsurface((x * TILE, y * TILE, TILE, TILE))
    return pygame.image.tobytes(tile, "RGB")


def test_walls_know_their_open_sides(kit):
    atlas, game_map = SpriteAtlas(kit.content), kit.world(5).game_map
    game_map.tiles[:] = TileType.WALL
    game_map.decor[:] = 0
    game_map.biome[:] = 0
    game_map.tiles[5:8, 5:8] = TileType.FLOOR
    surface = MapSurfaceBuilder(atlas).build(game_map)
    painter = atlas.tiles
    assert cut(surface, 6, 4) == cut(painter.wall_face(0, 10 % WALL_LOOKS), 0, 0)
    assert cut(surface, 6, 8) == cut(painter.wall_top(0, "n"), 0, 0)
    assert cut(surface, 4, 6) == cut(painter.wall_top(0, "e"), 0, 0)
    assert cut(surface, 8, 6) == cut(painter.wall_top(0, "w"), 0, 0)
    assert surface.get_at((11 * TILE, 11 * TILE))[:3] == DEEP_WALL


def test_every_area_paints_its_own_tiles(kit):
    painter = SpriteAtlas(kit.content).tiles
    looks = {cut(painter.obstacle(i, 0), 0, 0) for i in range(len(kit.content.biomes))}
    assert len(looks) == len(kit.content.biomes)
