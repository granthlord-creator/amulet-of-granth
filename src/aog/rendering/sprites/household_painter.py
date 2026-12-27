"""
Classes or Structs:
    HouseholdPainter: Draws the everyday things that people leave in the halls.

Purpose:
    This module gives crates, beds, urns and campfires their pictures.
    They show that somebody lives in the Dungeon and works in the Crypts.
    The shapes live in a data file, so a new object needs no new drawing code.

Description:
    HouseholdPainter reads coloured boxes from household json and draws them on the pixel canvas.
    Standing things get the dark outline of the other sprites, and flat stains stay soft.
    It works on the main thread, because it creates pygame surfaces.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pygame

from aog.rendering.constants import TILE
from aog.rendering.sprites.pixel_canvas import canvas, finish

HOUSEHOLD_FILE = Path(__file__).resolve().parents[2] / "data" / "art" / "household.json"


class HouseholdPainter:
    def __init__(self) -> None:
        self._records: dict[str, Any] = json.loads(HOUSEHOLD_FILE.read_text(encoding="utf-8"))

    def knows(self, name: str) -> bool:
        return name in self._records

    def paint(self, name: str) -> pygame.Surface:
        """One tile-sized picture."""
        record = self._records[name]
        art = canvas()
        for color, *box in record["shapes"]:
            art.fill(color, box)
        if record["outlined"]:
            return finish(art)
        return pygame.transform.scale(art, (TILE, TILE))
