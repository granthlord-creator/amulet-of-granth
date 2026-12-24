"""
Classes or Structs:
    None

Purpose:
    This module turns a full spell colour into a light of the right strength.
    Light is added to the picture, so an undimmed colour would wash everything out.
    Halos, flashes and glowing ground share the same small calculation.

Description:
    The dimmed function multiplies each channel by a share from zero to one.
    It is a pure function that returns a new colour tuple.
    Both the feedback classes and the light collector use it.
"""

from __future__ import annotations

from aog.core.types import Color


def dimmed(color: Color, share: float) -> Color:
    red, green, blue = (round(c * share) for c in color)
    return red, green, blue
