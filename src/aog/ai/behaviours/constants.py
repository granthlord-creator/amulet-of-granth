"""
Classes or Structs:
    None

Purpose:
    This module names the numbers behind monster behaviours.
    They are first drafts, so they sit together where they are easy to tune.
    Distances count diagonal steps as one, like every other range in the game.

Description:
    Percentages are whole numbers and ranges are tiles.
    Turn counts are actions of the monster itself, so fast monsters spend them sooner.
    Per-monster values such as retreat_range live in monsters json instead.
"""

from __future__ import annotations

SHOOTER_HOLD_RANGE = 4
MAX_RETREATS = 4

FLEE_HEALTH_PCT = 30
FLEE_TURNS = 10
FRIEND_RANGE = 10
FRIEND_GROUP_RANGE = 4
MAX_FRIENDS = 2
PACK_RANGE = 4

CALL_RANGE = 8
GUARD_RANGE = 8
TURN_ACTIONS = 3
DRUM_RANGE = 6
