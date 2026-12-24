"""
Classes or Structs:
    None

Purpose:
    This module holds the few constants that every layer of the game agrees on.
    The length of one turn in time units is used by the world, the rules and the interface.
    Defining it at the bottom of the dependency tree avoids import cycles.

Description:
    TICK is the number of time units in one turn at normal speed.
    A speed-ten creature moves once per tick, and slow effects such as poison tick once per tick.
    Package-specific numbers live in each package's own constants module.
"""

from __future__ import annotations

TICK = 100
