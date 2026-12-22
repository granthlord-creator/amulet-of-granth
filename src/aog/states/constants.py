"""
Classes or Structs:
    None

Purpose:
    This module holds the few numbers shared by the menu screens.
    The title and the loading screens show the same large hourglass.
    New runs without a chosen seed and test runs take their defaults from here.

Description:
    GLASS_DOTS and GLASS_SCALE size the large hourglass, and SAND_CYCLE is one full run of it.
    DEFAULT_CLASS is used by test runs that skip the class screen.
    SEED_RANGE limits random seeds to numbers that are easy to write down.
"""

from __future__ import annotations

GLASS_DOTS = (41, 60)
GLASS_SCALE = 4
SAND_CYCLE = 8.0
STREAM_RATE = 12
DEFAULT_CLASS = "warrior"
SEED_RANGE = 1_000_000
