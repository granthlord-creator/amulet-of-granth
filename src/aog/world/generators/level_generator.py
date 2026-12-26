"""
Classes or Structs:
    LevelGenerator: Builds a finished GameMap for one floor from a seeded random stream.

Purpose:
    This module runs the whole terrain pipeline for a floor.
    It picks a layout, stamps vaults, removes cut-off parts, scatters features and places stairs.
    Being pure and seeded, it can run on a worker thread and always gives the same map.

Description:
    LevelGenerator is a Template Method over the pipeline steps, each held by a small collaborator.
    The layout is a Strategy chosen by weight from the biome table for this floor.
    It retries a layout up to twenty times when the open area comes out too small.
"""

from __future__ import annotations

import random

import numpy as np

from aog.content.content_registry import ContentRegistry
from aog.world.constants import (
    FIXED_LAYOUTS,
    GENERATION_ATTEMPTS,
    MAP_HEIGHT,
    MAP_WIDTH,
    MIN_FLOOR_TILES,
    OPEN_LAYOUTS,
    TILE_VARIANTS,
    UNBLENDED_LAYOUTS,
)
from aog.world.game_map import GameMap
from aog.world.generators.coffin_placer import CoffinPlacer
from aog.world.generators.corner_opener import CornerOpener
from aog.world.generators.feature_blender import FeatureBlender
from aog.world.generators.feature_scatterer import FeatureScatterer
from aog.world.generators.layout_registry import LayoutRegistry
from aog.world.generators.region_connector import RegionConnector
from aog.world.generators.region_pruner import RegionPruner
from aog.world.generators.stair_placer import StairPlacer
from aog.world.generators.vault_stamper import VaultStamper
from aog.world.tile_type import TileType


class LevelGenerator:
    """Pure, seeded floor builder."""

    def __init__(self, content: ContentRegistry, layouts: LayoutRegistry | None = None) -> None:
        self._content = content
        self._layouts = layouts or LayoutRegistry()
        self._blender = FeatureBlender()
        self._connector = RegionConnector()
        self._vaults = VaultStamper(content)
        self._pruner = RegionPruner()
        self._corners = CornerOpener()
        self._coffins = CoffinPlacer()
        self._scatterer = FeatureScatterer()
        self._stairs = StairPlacer()

    @property
    def layouts(self) -> LayoutRegistry:
        return self._layouts

    def generate(
        self,
        rng: random.Random,
        biome_index: int = 0,
        floor: int = 1,
        up: bool = False,
        down: bool = True,
        width: int = MAP_WIDTH,
        height: int = MAP_HEIGHT,
        layout: str | None = None,
    ) -> GameMap:
        biome = self._content.biomes[biome_index]
        game_map = GameMap(width, height)
        for _ in range(GENERATION_ATTEMPTS):
            game_map = GameMap(width, height)
            game_map.biome[:] = biome_index
            game_map.layout = layout or self._pick_layout(rng, biome_index, floor)
            self._layouts.get(game_map.layout).carve(game_map, rng)
            if game_map.layout not in UNBLENDED_LAYOUTS:
                self._blender.blend(game_map, rng, biome.regions)
            if game_map.layout not in FIXED_LAYOUTS:
                self._connector.connect(game_map, rng, loops=rng.randint(2, 5))
                self._vaults.stamp(game_map, rng, biome, floor)
            self._pruner.prune(game_map)
            self._corners.open(game_map)
            if np.count_nonzero(game_map.tiles == TileType.FLOOR) >= MIN_FLOOR_TILES:
                break
        fixed = game_map.layout in FIXED_LAYOUTS
        if not fixed:
            self._coffins.place(game_map, rng, biome.coffins)
        density = self._obstacle_density(game_map.layout, 0.0 if fixed else biome.obstacle_density)
        self._scatterer.scatter(game_map, rng, biome, density)
        self._stairs.place(game_map, rng, up, down)
        game_map.variant[:] = np.array(
            [[rng.randrange(TILE_VARIANTS) for _ in range(height)] for _ in range(width)],
            dtype=np.int8,
        )
        return game_map

    def _pick_layout(self, rng: random.Random, biome_index: int, floor: int) -> str:
        choices = self._content.biomes[biome_index].layouts_for_floor(floor)
        return rng.choices([c.name for c in choices], [c.weight for c in choices])[0]

    @staticmethod
    def _obstacle_density(layout: str, base: float) -> float:
        return base * (2 if layout in OPEN_LAYOUTS else 1)
