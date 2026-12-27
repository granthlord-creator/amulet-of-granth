"""
Classes or Structs:
    FixturePlacer: Decides where a finished floor has torches, embers and other fixed lights.

Purpose:
    This module furnishes a floor with light after the level has been generated.
    The level generator and saved games stay untouched, because the lights are worked out again.
    The same floor always gets the same torches, also after a rewind or a reload.

Description:
    FixturePlacer is a pure Factory whose random stream is seeded from the map's own tiles.
    Torches hang on walls that face the viewer, and a minimum spacing keeps pools of dark between.
    Scorch marks smoulder, and stairs and crystals shine with their own colour.
"""

from __future__ import annotations

import random
import zlib

import numpy as np

from aog.core.types import Point
from aog.rendering.lighting.constants import TORCH_SPACING
from aog.rendering.lighting.light_fixture import FixtureKind, LightFixture
from aog.world.decor_type import DecorType
from aog.world.game_map import GameMap
from aog.world.prop_type import BURNING_PROPS, PropType
from aog.world.tile_type import TileType

BURNING = sorted(BURNING_PROPS)


class FixturePlacer:
    @classmethod
    def place(
        cls,
        game_map: GameMap,
        torches: float,
        crystal_biomes: frozenset[int] = frozenset(),
        window_biomes: frozenset[int] = frozenset(),
    ) -> tuple[LightFixture, ...]:
        """Torches is the share of the possible spots that really hold a burning torch."""
        fixtures = []
        for point in cls._torches(game_map, torches):
            glass = int(game_map.biome[point]) in window_biomes
            kind = FixtureKind.WINDOW if glass else FixtureKind.TORCH
            fixtures.append(LightFixture(kind, *point))
        burning = (game_map.decor == DecorType.CANDLES) & (game_map.tiles == TileType.FLOOR)
        burning |= np.isin(game_map.prop, BURNING) & (game_map.tiles == TileType.FURNITURE)
        fixtures += [LightFixture(FixtureKind.CANDLES, *p) for p in cls._points(burning)]
        campfires = (game_map.prop == PropType.CAMPFIRE) & (game_map.tiles == TileType.FURNITURE)
        fixtures += [LightFixture(FixtureKind.CAMPFIRE, *p) for p in cls._points(campfires)]
        scorched = (game_map.decor == DecorType.SCORCH) & (game_map.tiles == TileType.FLOOR)
        fixtures += [LightFixture(FixtureKind.EMBERS, *p) for p in cls._points(scorched)]
        for tile, kind in (
            (TileType.STAIRS_DOWN, FixtureKind.STAIRS_DOWN),
            (TileType.STAIRS_UP, FixtureKind.STAIRS_UP),
        ):
            fixtures += [LightFixture(kind, *p) for p in cls._points(game_map.tiles == tile)]
        if crystal_biomes:
            crystals = (game_map.tiles == TileType.OBSTACLE) & np.isin(
                game_map.biome, list(crystal_biomes)
            )
            fixtures += [LightFixture(FixtureKind.CRYSTAL, *p) for p in cls._points(crystals)]
        return tuple(fixtures)

    @classmethod
    def _torches(cls, game_map: GameMap, share: float) -> list[Point]:
        tiles = game_map.tiles
        facing = np.zeros(tiles.shape, dtype=bool)
        facing[:, :-1] = (tiles[:, :-1] == TileType.WALL) & (tiles[:, 1:] == TileType.FLOOR)
        spots = cls._points(facing)
        rng = random.Random(zlib.crc32(tiles.tobytes()))
        rng.shuffle(spots)
        chosen: list[Point] = []
        for x, y in spots:
            if all(max(abs(x - a), abs(y - b)) >= TORCH_SPACING for a, b in chosen):
                chosen.append((x, y))
        return chosen[: round(len(chosen) * share)]

    @staticmethod
    def _points(mask: np.ndarray) -> list[Point]:
        return [(int(x), int(y)) for x, y in np.argwhere(mask)]
