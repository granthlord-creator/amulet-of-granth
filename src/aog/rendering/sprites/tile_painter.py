"""
Classes or Structs:
    TilePainter: Paints floor, wall, obstacle and stair tiles for a biome.

Purpose:
    This module is the one place that turns a kind of tile into a picture.
    Smaller painters draw the floors, the walls and the objects on them.
    Replacing one of them changes the look of every area at once.

Description:
    TilePainter is a Facade that reads biome colours from the injected ContentRegistry.
    Each method returns a surface of one tile that the MapSurfaceBuilder keeps for reuse.
    It must run on the main thread because it creates pygame surfaces.
"""

from __future__ import annotations

import pygame

from aog.content.biome_template import BiomeTemplate
from aog.content.content_registry import ContentRegistry
from aog.core.types import Color
from aog.rendering.sprites.color_mood import cool
from aog.rendering.sprites.fixture_painter import FixturePainter
from aog.rendering.sprites.floor_painter import FloorPainter
from aog.rendering.sprites.gothic_wall_painter import GothicWallPainter
from aog.rendering.sprites.themed_wall_painter import ThemedWallPainter
from aog.rendering.sprites.wall_painter import WallPainter

BRICK = "brick"


class TilePainter:
    def __init__(self, content: ContentRegistry) -> None:
        self._content = content

    def _biome(self, index: int) -> BiomeTemplate:
        return self._content.biomes[index]

    def floor(self, biome_index: int, variant: int) -> pygame.Surface:
        return FloorPainter.paint(self._biome(biome_index), variant)

    def wall_face(self, biome_index: int, variant: int) -> pygame.Surface:
        biome = self._biome(biome_index)
        if ThemedWallPainter.knows(biome.wall_style):
            return ThemedWallPainter.face(biome, variant)
        gothic = biome.wall_style != BRICK
        return (GothicWallPainter if gothic else WallPainter).face(biome, variant)

    def wall_top(self, biome_index: int, open_sides: str) -> pygame.Surface:
        return WallPainter.top(self._biome(biome_index), open_sides)

    def obstacle(self, biome_index: int, variant: int) -> pygame.Surface:
        s = self.floor(biome_index, variant)
        s.blit(self.fixture(biome_index), (0, 0))
        return s

    def fixture(self, biome_index: int) -> pygame.Surface:
        """The pillar, tree or crystal of a biome without the floor under it."""
        return FixturePainter.obstacle(self._biome(biome_index))

    def kerb(self, biome_index: int) -> Color:
        """The colour of the stones that mark where an area begins."""
        return cool(self._biome(biome_index).wall, 0.92)

    def stairs_down(self, biome_index: int, variant: int) -> pygame.Surface:
        return FixturePainter.stairs(self._biome(biome_index), down=True)

    def stairs_up(self, biome_index: int, variant: int) -> pygame.Surface:
        return FixturePainter.stairs(self._biome(biome_index), down=False)
