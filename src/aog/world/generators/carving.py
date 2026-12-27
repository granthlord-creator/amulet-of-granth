"""
Classes or Structs:
    None

Purpose:
    This module holds the drawing primitives the layout generators share.
    Rectangles, ellipses, corridors and mazes appear in several layouts.
    Sharing them keeps each layout file short and focused on its own idea.

Description:
    Each function writes FLOOR into the map's tile array in place.
    Corridors bend once at a random corner and mazes use an iterative recursive backtracker.
    The maze can knock out a share of its walls so it has loops for flanking.
"""

from __future__ import annotations

import random

from aog.core.types import Point
from aog.world.game_map import GameMap
from aog.world.tile_type import TileType


def carve_rect(game_map: GameMap, x: int, y: int, w: int, h: int) -> None:
    game_map.tiles[x : x + w, y : y + h] = TileType.FLOOR


def carve_ellipse(game_map: GameMap, x: int, y: int, w: int, h: int) -> None:
    cx, cy = x + (w - 1) / 2, y + (h - 1) / 2
    for ix in range(x, x + w):
        for iy in range(y, y + h):
            if ((ix - cx) / (w / 2)) ** 2 + ((iy - cy) / (h / 2)) ** 2 <= 1.0:
                game_map.tiles[ix, iy] = TileType.FLOOR


def carve_corridor(game_map: GameMap, rng: random.Random, a: Point, b: Point) -> None:
    (x1, y1), (x2, y2) = a, b
    corner = (x2, y1) if rng.random() < 0.5 else (x1, y2)
    for (sx, sy), (ex, ey) in (((x1, y1), corner), (corner, (x2, y2))):
        game_map.tiles[min(sx, ex) : max(sx, ex) + 1, min(sy, ey) : max(sy, ey) + 1] = (
            TileType.FLOOR
        )


def carve_maze(
    game_map: GameMap, rng: random.Random, x0: int, y0: int, x1: int, y1: int, braid: float = 0.1
) -> None:
    """Recursive-backtracker maze on odd coordinates inside a box."""
    tiles = game_map.tiles
    cells = [(x, y) for x in range(x0, x1 + 1, 2) for y in range(y0, y1 + 1, 2)]
    if not cells:
        return
    seen = {cells[0]}
    stack = [cells[0]]
    tiles[cells[0]] = TileType.FLOOR
    while stack:
        x, y = stack[-1]
        neighbours = [
            (x + dx, y + dy)
            for dx, dy in ((2, 0), (-2, 0), (0, 2), (0, -2))
            if x0 <= x + dx <= x1 and y0 <= y + dy <= y1 and (x + dx, y + dy) not in seen
        ]
        if not neighbours:
            stack.pop()
            continue
        nx, ny = rng.choice(neighbours)
        tiles[(x + nx) // 2, (y + ny) // 2] = TileType.FLOOR
        tiles[nx, ny] = TileType.FLOOR
        seen.add((nx, ny))
        stack.append((nx, ny))
    _braid(game_map, rng, x0, y0, x1, y1, braid)


def _braid(
    game_map: GameMap, rng: random.Random, x0: int, y0: int, x1: int, y1: int, braid: float
) -> None:
    tiles = game_map.tiles
    floor, wall = TileType.FLOOR, TileType.WALL
    for x in range(x0 + 1, x1):
        for y in range(y0 + 1, y1):
            if tiles[x, y] == wall and rng.random() < braid:
                if (tiles[x - 1, y] == floor and tiles[x + 1, y] == floor) or (
                    tiles[x, y - 1] == floor and tiles[x, y + 1] == floor
                ):
                    tiles[x, y] = floor
