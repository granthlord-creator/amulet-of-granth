"""
Classes or Structs:
    None

Purpose:
    This module numbers the places that lie outside the order of the floors.
    A portal leads there, so no stairs and no depth belong to them.
    Every part of the game asks here before it treats a number as a floor.

Description:
    The numbers start far above the last floor, so both can share the same dictionaries.
    The temple is the first such place, and other portals can add theirs here.
    The module holds constants only, so it can be imported from anywhere.
"""

from __future__ import annotations

TEMPLE = 100
TEMPLE_BIOME = "temple"
TEMPLE_NAME = "The Polytheistic Temple"
