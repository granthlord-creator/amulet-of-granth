"""Procedural level generation.

Rooms (some rectangular halls, some round caverns) joined by corridors, then
split into biome regions with a Voronoi partition. Each biome decorates its
rooms with large sight-blocking obstacles and gets its own monster table.

Obstacles are only placed on tiles whose 8 neighbours are all open floor, so
a lone obstacle can never cut the map in two (movement is 8-directional).
"""

from __future__ import annotations

import random

import numpy as np

from .data import BIOMES

WALL, FLOOR, OBSTACLE = 0, 1, 2

MAP_W, MAP_H = 64, 40


class Level:
    """Immutable-after-generation terrain. Arrays are indexed [x, y]."""

    def __init__(self, width: int, height: int):
        self.width = width
        self.height = height
        self.tiles = np.full((width, height), WALL, dtype=np.int8)
        self.biome = np.zeros((width, height), dtype=np.int8)
        self.variant = np.zeros((width, height), dtype=np.int8)  # cosmetic only
        self.rooms: list[tuple[int, int, int, int]] = []  # x, y, w, h
        self.walkable = np.zeros((width, height), dtype=bool)
        self.transparent = np.zeros((width, height), dtype=bool)

    def finalize(self) -> None:
        self.walkable = self.tiles == FLOOR
        self.transparent = self.tiles == FLOOR

    def in_bounds(self, x: int, y: int) -> bool:
        return 0 <= x < self.width and 0 <= y < self.height

    def room_center(self, i: int) -> tuple[int, int]:
        x, y, w, h = self.rooms[i]
        return x + w // 2, y + h // 2


def _carve_room(level: Level, rng: random.Random, x: int, y: int, w: int, h: int) -> None:
    if rng.random() < 0.35:
        # Round cavern
        cx, cy = x + (w - 1) / 2, y + (h - 1) / 2
        for ix in range(x, x + w):
            for iy in range(y, y + h):
                if ((ix - cx) / (w / 2)) ** 2 + ((iy - cy) / (h / 2)) ** 2 <= 1.0:
                    level.tiles[ix, iy] = FLOOR
    else:
        level.tiles[x:x + w, y:y + h] = FLOOR


def _carve_corridor(level: Level, rng: random.Random, a: tuple[int, int], b: tuple[int, int]) -> None:
    (x1, y1), (x2, y2) = a, b
    if rng.random() < 0.5:
        corner = (x2, y1)
    else:
        corner = (x1, y2)
    for (sx, sy), (ex, ey) in (((x1, y1), corner), (corner, (x2, y2))):
        for x in range(min(sx, ex), max(sx, ex) + 1):
            for y in range(min(sy, ey), max(sy, ey) + 1):
                level.tiles[x, y] = FLOOR


def generate_level(rng: random.Random, width: int = MAP_W, height: int = MAP_H) -> Level:
    level = Level(width, height)

    # 1. Rooms
    for _ in range(200):
        if len(level.rooms) >= 14:
            break
        w, h = rng.randint(6, 13), rng.randint(5, 10)
        x, y = rng.randint(1, width - w - 2), rng.randint(1, height - h - 2)
        if any(x - 2 < rx + rw and rx - 2 < x + w and y - 2 < ry + rh and ry - 2 < y + h
               for rx, ry, rw, rh in level.rooms):
            continue
        level.rooms.append((x, y, w, h))
        _carve_room(level, rng, x, y, w, h)

    # 2. Connect rooms in a chain (sorted left to right), plus a few loops
    order = sorted(range(len(level.rooms)), key=lambda i: level.room_center(i))
    for a, b in zip(order, order[1:]):
        _carve_corridor(level, rng, level.room_center(a), level.room_center(b))
    for _ in range(3):
        a, b = rng.sample(range(len(level.rooms)), 2)
        _carve_corridor(level, rng, level.room_center(a), level.room_center(b))

    # 3. Biome regions: Voronoi around spread-out room centres. Room 0 (the
    #    start) always seeds the first, gentlest biome.
    seeds = [level.room_center(0)]
    candidates = [level.room_center(i) for i in range(1, len(level.rooms))]
    while len(seeds) < len(BIOMES) and candidates:
        far = max(candidates, key=lambda c: min(abs(c[0] - s[0]) + abs(c[1] - s[1]) for s in seeds))
        seeds.append(far)
        candidates.remove(far)
    xs, ys = np.indices((width, height))
    dists = np.stack([np.hypot(xs - sx, ys - sy) for sx, sy in seeds])
    level.biome[:] = np.argmin(dists, axis=0).astype(np.int8)

    # 4. Big obstacles inside rooms (never adjacent to anything solid)
    for i, (rx, ry, rw, rh) in enumerate(level.rooms):
        if i == 0:
            continue  # keep the starting room clear
        for x in range(rx + 1, rx + rw - 1):
            for y in range(ry + 1, ry + rh - 1):
                biome = BIOMES[level.biome[x, y]]
                if rng.random() >= biome.obstacle_density:
                    continue
                if np.all(level.tiles[x - 1:x + 2, y - 1:y + 2] == FLOOR):
                    level.tiles[x, y] = OBSTACLE

    level.variant[:] = np.array([[rng.randrange(4) for _ in range(height)] for _ in range(width)], dtype=np.int8)
    level.finalize()
    return level
