"""
Classes or Structs:
    RoomsLayoutGenerator: Layout of halls and round chambers joined by corridors.

Purpose:
    This module builds the classic dungeon of separate rooms.
    It is the most common layout on the early floors of the Ashen Halls.
    Extra corridors create loops so fights can be escaped.

Description:
    RoomsLayoutGenerator is a BaseLayoutGenerator Strategy.
    It places up to thirteen non-overlapping rectangles or ellipses, then links their centres in
    order.
    Three more random corridors join random room pairs.
"""

from __future__ import annotations

import random

from aog.world.game_map import GameMap
from aog.world.generators.base_layout_generator import BaseLayoutGenerator
from aog.world.generators.carving import carve_corridor, carve_ellipse, carve_rect


class RoomsLayoutGenerator(BaseLayoutGenerator):
    name = "rooms"

    def carve(self, game_map: GameMap, rng: random.Random) -> None:
        width, height = game_map.width, game_map.height
        rooms: list[tuple[int, int, int, int]] = []
        for _ in range(250):
            if len(rooms) >= 13:
                break
            w, h = rng.randint(5, 12), rng.randint(4, 9)
            x, y = rng.randint(2, width - w - 2), rng.randint(2, height - h - 2)
            if any(
                x - 2 < rx + rw and rx - 2 < x + w and y - 2 < ry + rh and ry - 2 < y + h
                for rx, ry, rw, rh in rooms
            ):
                continue
            rooms.append((x, y, w, h))
            (carve_ellipse if rng.random() < 0.3 else carve_rect)(game_map, x, y, w, h)
        centers = sorted((x + w // 2, y + h // 2) for x, y, w, h in rooms)
        for a, b in zip(centers, centers[1:]):
            carve_corridor(game_map, rng, a, b)
        for _ in range(3):
            a, b = rng.sample(centers, 2)
            carve_corridor(game_map, rng, a, b)
