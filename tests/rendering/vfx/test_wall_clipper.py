"""
Classes or Structs:
    None

Purpose:
    These tests keep blood and blasts from covering walls and pillars.
    A small room with a pillar and a neighbouring room shows where a picture may be seen.
    They also make sure that pictures in the open are drawn without any cut.

Description:
    A plain white picture is drawn over a hand-made GameMap, and single pixels are checked.
    A stub stands in for the TilePainter and draws every pillar as a narrow column.
    Pygame runs with the dummy video driver, so no window opens.
"""

from __future__ import annotations

import pygame
import pytest

from aog.effects.vfx.constants import GROUND, OVER
from aog.rendering.constants import TILE
from aog.rendering.vfx.wall_clipper import WallClipper
from aog.world.game_map import GameMap
from aog.world.tile_type import TileType

SIZE = 9
WHITE = (255, 255, 255, 255)


class PillarStub:
    @staticmethod
    def fixture(biome: int) -> pygame.Surface:
        s = pygame.Surface((TILE, TILE), pygame.SRCALPHA)
        s.fill(WHITE, (TILE // 2 - 2, 0, 4, TILE))
        return s


@pytest.fixture
def room() -> GameMap:
    """Floor at 1-3, a wall at column 4, another room at 5-7 and a pillar at (2, 2)."""
    game_map = GameMap(SIZE, SIZE)
    game_map.tiles[1:4, 2:5] = TileType.FLOOR
    game_map.tiles[5:8, 2:5] = TileType.FLOOR
    game_map.tiles[2, 2] = TileType.OBSTACLE
    game_map.finalize()
    return game_map


def draw(game_map: GameMap, layer: str, source=(3, 3), **options) -> pygame.Surface:
    screen = pygame.Surface((SIZE * TILE, SIZE * TILE))
    image = pygame.Surface(screen.get_size(), pygame.SRCALPHA)
    image.fill(WHITE)
    clipper = WallClipper(PillarStub())
    clipper.blit(screen, game_map, image, (0, 0), (source,), layer, (0, 0), **options)
    return screen


def lit(screen: pygame.Surface, x: int, y: int, dx: int = 2) -> bool:
    return screen.get_at((x * TILE + dx, y * TILE + TILE // 2))[0] > 0


@pytest.mark.parametrize("layer", [GROUND, OVER])
def test_effects_stay_in_their_own_room(room, layer):
    screen = draw(room, layer)
    assert lit(screen, 1, 4) and lit(screen, 3, 3)
    assert not lit(screen, 4, 3) and not lit(screen, 6, 3)
    assert not lit(screen, 2, 5)


def test_only_the_air_covers_the_wall_behind(room):
    assert not lit(draw(room, GROUND), 3, 1)
    over = draw(room, OVER)
    assert lit(over, 3, 1) and not lit(over, 3, 0)


@pytest.mark.parametrize("layer", [GROUND, OVER])
def test_a_pillar_stands_in_front(room, layer):
    screen = draw(room, layer)
    assert lit(screen, 2, 2)
    assert not lit(screen, 2, 2, TILE // 2)


def test_light_from_the_sky_is_not_broken(room):
    screen = draw(room, OVER, (2, 4), falling=True)
    assert lit(screen, 2, 2, TILE // 2) and lit(screen, 2, 0)
    assert not lit(screen, 4, 3)


def test_hidden_tiles_are_left_out(room):
    screen = draw(room, GROUND, hidden=frozenset({(1, 4)}))
    assert not lit(screen, 1, 4) and lit(screen, 2, 4)


def test_a_creature_pushed_into_a_wall_still_shows_its_effect(room):
    assert lit(draw(room, GROUND, (4, 3)), 3, 3)


def test_a_new_floor_is_cut_anew(room):
    clipper = WallClipper(PillarStub())
    image = pygame.Surface((TILE, TILE), pygame.SRCALPHA)
    image.fill(WHITE)
    solid = GameMap(SIZE, SIZE)
    for game_map, shown in ((room, True), (solid, False)):
        screen = pygame.Surface((SIZE * TILE, SIZE * TILE))
        corner = (3 * TILE, 3 * TILE)
        clipper.blit(screen, game_map, image, corner, ((3, 3),), GROUND, (0, 0))
        assert lit(screen, 3, 3) is shown
