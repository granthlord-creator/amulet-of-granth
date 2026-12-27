"""
Classes or Structs:
    LightingMode: How much light and air the dungeon is drawn with.

Purpose:
    This module lets every player and every computer have a comfortable picture.
    Some people cannot stand flickering light, and some screens are too dark for shadows.
    The rules are the same in every mode, because light is only decoration.

Description:
    LightingMode is an Enum whose value is stored in the settings file.
    FULL has flicker and flashes, and STEADY keeps the light but holds it still.
    OFF draws the plain picture without light, halos or drifting particles.
"""

from __future__ import annotations

from enum import Enum


class LightingMode(Enum):
    FULL = "full"
    STEADY = "steady"
    OFF = "off"

    @property
    def lit(self) -> bool:
        return self is not LightingMode.OFF

    @property
    def flickers(self) -> bool:
        return self is LightingMode.FULL
