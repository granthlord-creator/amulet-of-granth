"""
Classes or Structs:
    ArtSheet: One PNG of equal cells whose names are listed in a JSON file.

Purpose:
    Heroes, gear and monsters are drawn on sheets that an artist can open and edit.
    This module finds a drawing on its sheet by name, so the code holds no coordinates.
    Adding a drawing means adding a cell and its name.

Description:
    ArtSheet reads the pair of files once and cuts cells when asked.
    The cell method returns a fresh copy that the caller may repaint.
    Pictures are loaded on the main thread, like every pygame surface.
"""

from __future__ import annotations

import json

import pygame

from aog.effects.vfx.effect_book import ART_DIR


class ArtSheet:
    def __init__(self, name: str) -> None:
        plan = json.loads((ART_DIR / f"{name}.json").read_text(encoding="utf-8"))
        self._sheet = pygame.image.load(ART_DIR / f"{name}.png")
        self._size: int = plan["cell"]
        self._columns: int = plan["columns"]
        self._places = {key: i for i, key in enumerate(plan["names"])}

    @property
    def names(self) -> tuple[str, ...]:
        return tuple(self._places)

    def cell(self, name: str) -> pygame.Surface:
        place, size = self._places[name], self._size
        corner = (place % self._columns * size, place // self._columns * size)
        out = pygame.Surface((size, size), pygame.SRCALPHA)
        out.blit(self._sheet, (0, 0), (*corner, size, size))
        return out
