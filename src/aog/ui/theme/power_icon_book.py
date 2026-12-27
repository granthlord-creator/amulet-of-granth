"""
Classes or Structs:
    PowerIconBook: The drawings of every ability and spell, read from power_icons.json.

Purpose:
    This module gives each power a picture of its own that is known by its shape.
    Three fire spells used to share one flame, so the buttons had to be read by position.
    Keeping the drawings as text makes them easy to redraw without a paint program.

Description:
    Each drawing has eleven rows of eleven letters, and every letter is one ink.
    A dot is empty, and a power without a drawing gets the question mark named UNKNOWN.
    The file is read once when the theme is built and never changes afterwards.
"""

from __future__ import annotations

import json
from pathlib import Path

from aog.core.types import Color

POWER_ICONS_FILE = Path(__file__).resolve().parents[2] / "data" / "power_icons.json"
POWER_DOTS = 11
UNKNOWN = "unknown"


class PowerIconBook:
    def __init__(self, path: Path = POWER_ICONS_FILE) -> None:
        record = json.loads(path.read_text(encoding="utf-8"))
        self.inks: dict[str, Color] = {ink: tuple(rgb) for ink, rgb in record["inks"].items()}
        self._rows: dict[str, tuple[str, ...]] = {
            key: tuple(rows) for key, rows in record["icons"].items()
        }

    @property
    def keys(self) -> tuple[str, ...]:
        return tuple(self._rows)

    def rows(self, key: str) -> tuple[str, ...]:
        return self._rows.get(key, self._rows[UNKNOWN])
