"""
Classes or Structs:
    TemplePainter: Cuts the marble, gold and silver pictures of the temple.

Purpose:
    This module holds every picture that only the Polytheistic Temple and its portal need.
    White marble, gold and silver set the hall apart from every other place in the game.
    The pictures lie on a sheet of their own, so an artist can open and change them.

Description:
    TemplePainter reads the temple sheet once and keeps the enlarged pictures (Flyweight
    pattern).
    The corner method stands a tall picture with its foot on its tile.
    It runs on the main thread, like every pygame surface.
"""

from __future__ import annotations

import pygame

from aog.rendering.constants import TILE
from aog.rendering.sprites.art_sheet import ArtSheet

SCALE = 2
PORTAL_FRAMES, PORTAL_RATE = 12, 14


class TemplePainter:
    def __init__(self) -> None:
        self._sheet = ArtSheet("temple")
        self._pictures: dict[tuple[str, bool], pygame.Surface] = {}

    def picture(self, name: str, mirrored: bool = False) -> pygame.Surface:
        key = (name, mirrored)
        if key not in self._pictures:
            art = pygame.transform.scale_by(self._sheet.cell(name), SCALE)
            self._pictures[key] = pygame.transform.flip(art, mirrored, False)
        return self._pictures[key]

    def portal(self, clock: float) -> pygame.Surface:
        return self.picture(f"portal_{int(clock * PORTAL_RATE) % PORTAL_FRAMES}")

    @staticmethod
    def corner(art: pygame.Surface, left: int, top: int) -> tuple[int, int]:
        """Where the picture goes for a tile that starts at left and top."""
        return left - (art.get_width() - TILE) // 2, top - (art.get_height() - TILE)
