"""
Classes or Structs:
    PropPainter: Hands out the picture of everything that stands on a floor.

Purpose:
    This module gives coffins, graves and statues their pictures.
    They come from a drawn sheet like the monsters, and simple household things are painted.
    Pictures may be taller than a tile, which lets a statue rise before the wall.

Description:
    PropPainter is a Flyweight that keeps every enlarged picture once.
    Places are given by tile, and the picture stands centred on the tile's lower edge.
    It works on the main thread, because it creates pygame surfaces.
"""

from __future__ import annotations

import pygame

from aog.rendering.constants import TILE
from aog.rendering.sprites.art_sheet import ArtSheet
from aog.rendering.sprites.household_painter import HouseholdPainter
from aog.world.prop_type import PropType

OPEN_COFFIN, AJAR_COFFIN = "open_coffin", "ajar_coffin"


class PropPainter:
    def __init__(self) -> None:
        self._sheet = ArtSheet("props")
        self._household = HouseholdPainter()
        self._pictures: dict[tuple[str, bool], pygame.Surface] = {}

    def picture(self, name: str, mirrored: bool = False) -> pygame.Surface:
        key = (name, mirrored)
        if key not in self._pictures:
            if self._household.knows(name):
                art = self._household.paint(name)
            else:
                art = pygame.transform.scale_by(self._sheet.cell(name), 2)
            self._pictures[key] = pygame.transform.flip(art, mirrored, False)
        return self._pictures[key]

    def prop(self, kind: int, mirrored: bool = False) -> pygame.Surface:
        return self.picture(PropType(kind).name.lower(), mirrored)

    @staticmethod
    def corner(art: pygame.Surface, left: int, top: int) -> tuple[int, int]:
        """Where a picture's top left corner goes for a tile that starts at left and top."""
        return left - (art.get_width() - TILE) // 2, top - (art.get_height() - TILE)
