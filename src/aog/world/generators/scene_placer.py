"""
Classes or Structs:
    ScenePlacer: Walls a hand-made room into a floor and digs a way to its door.

Purpose:
    This module gives every scene a place of its own, whatever its size.
    Each one has a single door, so it is always a dead end worth walking into.
    Building it into the rock means that it does not need a large open space.

Description:
    ScenePlacer rates every position by how much open floor the room would cover.
    It tries the cheapest ones and takes the first that keeps the rest of the floor joined.
    A search through the rock then finds the shortest passage from the door to that floor.
"""

from __future__ import annotations

import random
from collections import deque

import numpy as np

from aog.content.scene_template import SceneTemplate
from aog.core.types import Point
from aog.world.game_map import GameMap
from aog.world.generators.component_labeler import ComponentLabeler
from aog.world.generators.set_piece_legend import SetPieceLegend
from aog.world.placed_scene import PlacedScene
from aog.world.tile_type import TileType

CHOICES = 40
JITTER = 12
LEAST_REST = 300
MOST_LOST = 0.12
LONGEST_PASSAGE = 30


class ScenePlacer:
    def place(self, game_map: GameMap, rng: random.Random, template: SceneTemplate) -> bool:
        """Build the scene where it disturbs the floor least; False when nothing fits."""
        mirrored = rng.random() < 0.5
        for left, top in self._corners(game_map, rng, template):
            scene = PlacedScene(template, left, top, mirrored)
            passage = self._passage(game_map, scene)
            if passage is not None:
                self._build(game_map, scene, passage)
                return True
        return False

    @staticmethod
    def _corners(game_map: GameMap, rng: random.Random, template: SceneTemplate) -> list[Point]:
        """The positions that cover the least open floor, best first."""
        width, height = template.width, template.height
        across, down = game_map.width - width + 1, game_map.height - height + 1
        if across <= 0 or down <= 0:
            return []
        used = (game_map.tiles != TileType.WALL) + 1000 * game_map.reserved.astype(np.int64)
        total = np.pad(used.cumsum(axis=0).cumsum(axis=1), ((1, 0), (1, 0)))
        cost = total[width:, height:] - total[:across, height:] - total[width:, :down]
        cost = cost + total[:across, :down]
        noise = np.array([rng.random() for _ in range(cost.size)]).reshape(cost.shape)
        order = np.argsort((cost + JITTER * noise).ravel(), kind="stable")[:CHOICES]
        spots = [divmod(int(i), down) for i in order]
        return [spot for spot in spots if cost[spot] < 1000]

    def _passage(self, game_map: GameMap, scene: PlacedScene) -> list[Point] | None:
        """The way from the door to the rest of the floor, or None if the room can't stand here."""
        x, y = scene.outside
        if not (1 <= x < game_map.width - 1 and 1 <= y < game_map.height - 1):
            return None
        if game_map.reserved[x, y]:
            return None
        rest = game_map.tiles == TileType.FLOOR
        rest[scene.area] = False
        labels, sizes = ComponentLabeler.label(rest & ~game_map.reserved)
        best = max(range(len(sizes)), key=lambda label: sizes[label])
        if sizes[best] < LEAST_REST or sum(sizes) - sizes[best] > MOST_LOST * sum(sizes):
            return None
        closed = game_map.reserved | (
            (game_map.tiles != TileType.FLOOR) & (game_map.tiles != TileType.WALL)
        )
        closed[scene.area] = True
        return self._shortest((x, y), closed, labels == best)

    @staticmethod
    def _shortest(start: Point, closed: np.ndarray, goal: np.ndarray) -> list[Point] | None:
        width, height = closed.shape
        came: dict[Point, Point | None] = {start: None}
        queue: deque[tuple[Point, int]] = deque([(start, 1)])
        while queue:
            tile, length = queue.popleft()
            if goal[tile]:
                path, step = [], tile
                while step is not None:
                    path.append(step)
                    step = came[step]
                return path
            if length > LONGEST_PASSAGE:
                return None
            for dx, dy in ((0, 1), (1, 0), (0, -1), (-1, 0)):
                near = (tile[0] + dx, tile[1] + dy)
                inside = 1 <= near[0] < width - 1 and 1 <= near[1] < height - 1
                if inside and near not in came and not closed[near]:
                    came[near] = tile
                    queue.append((near, length + 1))
        return None

    @staticmethod
    def _build(game_map: GameMap, scene: PlacedScene, passage: list[Point]) -> None:
        game_map.prop[scene.area] = 0
        game_map.decor[scene.area] = 0
        for point, cell in scene.cells():
            role = scene.template.cast.get(cell)
            SetPieceLegend.put(game_map, point, role.ground if role else cell)
        for point in passage:
            game_map.tiles[point] = TileType.FLOOR
        game_map.reserved[scene.area] = True
        game_map.scenes.append(scene)
