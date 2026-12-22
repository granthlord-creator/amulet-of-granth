"""
Classes or Structs:
    None

Purpose:
    This module holds the few numbers shared by the menu screens.
    The title and the loading screens show the same large hourglass.
    New runs without a chosen seed also take their limit from here.

Description:
    GLASS_DOTS and GLASS_SCALE size the large hourglass, and SAND_CYCLE is one full run of it.
    STREAM_RATE is how many drawings of falling sand are shown each second.
    SEED_RANGE limits random seeds to numbers that are easy to write down.
"""

from __future__ import annotations

GLASS_DOTS = (41, 60)
GLASS_SCALE = 4
SAND_CYCLE = 8.0
STREAM_RATE = 12
SEED_RANGE = 1_000_000
