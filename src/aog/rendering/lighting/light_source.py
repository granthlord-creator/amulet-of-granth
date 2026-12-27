"""
Classes or Structs:
    LightSource: Frozen description of one round light on the current frame.

Purpose:
    This module is the common language between things that shine and the light map.
    Torches, fireballs, burning monsters and flashes all become the same simple value.
    The light map never needs to know what kind of thing is glowing.

Description:
    LightSource is a frozen slotted dataclass with a centre in world pixels and a reach in tiles.
    The color is added to the light map, where NEUTRAL stands for an unchanged picture.
    The glow field sets the strength of the visible halo that is drawn around the source.
"""

from __future__ import annotations

from dataclasses import dataclass

from aog.core.types import Color


@dataclass(frozen=True, slots=True)
class LightSource:
    x: float
    y: float
    reach: float
    color: Color
    strength: float = 1.0
    glow: float = 0.0
