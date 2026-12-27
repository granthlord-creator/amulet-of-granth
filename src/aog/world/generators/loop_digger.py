"""
Classes or Structs:
    LoopDigger: Opens short passages between places that are close but far apart on foot.

Purpose:
    This module gives a floor more than one way around.
    Links between random places often saved no steps, so each one must now earn its place.
    Good loops let the player slip past a guard, or run in a circle instead of into a corner.

Description:
    LoopDigger follows the rule of Brogue and digs where a thin wall hides a long detour.
    Straight gaps come first, and a few bent passages then join places further apart.
    Rooms marked as reserved are never opened, so a hand-made room keeps its single door.
"""

from __future__ import annotations

import random

import numpy as np
import tcod

from aog.core.types import Point
from aog.world.game_map import GameMap
from aog.world.tile_type import TileType

THICKEST_WALL = 5
STRAIGHT_LINKS, BENT_LINKS = 12, 2
DETOUR, BENT_DETOUR = 20, 34
BENT_REACH = (6, 14)
BENT_TRIES = 20


class LoopDigger:
    def dig(self, game_map: GameMap, rng: random.Random) -> int:
        """Open the links that save a long walk; returns how many were dug."""
        gaps = self._gaps(game_map)
        rng.shuffle(gaps)
        dug = 0
        starts = np.array([path[0] for path in gaps]).reshape(-1, 2).T
        ends = np.array([path[-1] for path in gaps]).reshape(-1, 2).T
        useful = np.ones(len(gaps), dtype=bool)
        for number, path in enumerate(gaps):
            if dug >= STRAIGHT_LINKS:
                break
            if useful[number]:
                walk = self._walk_from(game_map, path[0], DETOUR)
                dug += self._open(game_map, path, walk, DETOUR)
                # Links only shorten ways, so gaps that are near each other now stay useless.
                useful &= walk[tuple(starts)] + walk[tuple(ends)] > 2 * DETOUR
        return dug + self._dig_bends(game_map, rng)

    @staticmethod
    def _walk_from(game_map: GameMap, tile: Point, steps: int) -> np.ndarray:
        """Walking distance, two per straight step; tiles beyond that many steps stay far."""
        x, y = tile
        left, top = max(0, x - steps), max(0, y - steps)
        near = slice(left, x + steps + 1), slice(top, y + steps + 1)
        ground = (game_map.tiles[near] == TileType.FLOOR).astype(np.int32)
        dist = tcod.path.maxarray(ground.shape, dtype=np.int32)
        dist[x - left, y - top] = 0
        tcod.path.dijkstra2d(dist, ground, 2, 3, out=dist)
        walk = np.full(game_map.tiles.shape, np.iinfo(np.int32).max, dtype=np.int64)
        walk[near] = dist
        return walk

    @staticmethod
    def _gaps(game_map: GameMap) -> list[list[Point]]:
        """Every straight way through a thin wall, with the floor tile at both ends."""
        tiles, found = game_map.tiles, []
        solid = (tiles == TileType.WALL) & ~game_map.reserved
        for x, y in np.argwhere(tiles == TileType.FLOOR).tolist():
            for dx, dy in ((1, 0), (0, 1)):
                path = [(x, y)]
                for step in range(1, THICKEST_WALL + 2):
                    tile = (x + dx * step, y + dy * step)
                    if not game_map.in_bounds(*tile):
                        break
                    path.append(tile)
                    if not solid[tile]:
                        if step > 1 and tiles[tile] == TileType.FLOOR:
                            found.append(path)
                        break
        return found

    def _dig_bends(self, game_map: GameMap, rng: random.Random) -> int:
        """Join places that no straight gap connects, with a corner on the way."""
        floor = np.argwhere(game_map.tiles == TileType.FLOOR)
        dug = 0
        for _ in range(BENT_TRIES):
            if dug >= BENT_LINKS:
                break
            ax, ay = (int(v) for v in floor[rng.randrange(len(floor))])
            reach = np.abs(floor - (ax, ay)).max(axis=1)
            near = floor[(reach >= BENT_REACH[0]) & (reach <= BENT_REACH[1])]
            if len(near):
                bx, by = (int(v) for v in near[rng.randrange(len(near))])
                path = self._bend(ax, ay, bx, by, rng)
                if self._passable(game_map, path):
                    walk = self._walk_from(game_map, path[0], BENT_DETOUR)
                    dug += self._open(game_map, path, walk, BENT_DETOUR)
        return dug

    @staticmethod
    def _bend(ax: int, ay: int, bx: int, by: int, rng: random.Random) -> list[Point]:
        across = [(x, 0) for x in range(ax, bx, 1 if bx > ax else -1)]
        down = [(0, y) for y in range(ay, by, 1 if by > ay else -1)]
        if rng.random() < 0.5:
            return [(x, ay) for x, _ in across] + [(bx, y) for _, y in down] + [(bx, by)]
        return [(ax, y) for _, y in down] + [(x, by) for x, _ in across] + [(bx, by)]

    @staticmethod
    def _passable(game_map: GameMap, path: list[Point]) -> bool:
        """Whether only rock and floor lie on the path, and no hand-made room."""
        diggable = (TileType.WALL, TileType.FLOOR)
        return all(
            not game_map.reserved[tile] and game_map.tiles[tile] in diggable for tile in path
        )

    @staticmethod
    def _open(game_map: GameMap, path: list[Point], walk: np.ndarray, detour: int) -> bool:
        """Dig along the path if walking around takes long enough."""
        if walk[path[-1]] <= 2 * detour:
            return False
        for tile in path:
            game_map.tiles[tile] = TileType.FLOOR
        return True
