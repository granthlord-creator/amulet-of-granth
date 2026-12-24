"""
Classes or Structs:
    None

Purpose:
    This module holds the numbers that decide how new floors are filled.
    The populator and the pastime assigner must agree on how close to the arrival point is too close.
    Keeping the mix of pastimes here makes it easy to tune how lively a floor feels.

Description:
    NEAR_DISTANCE is a walking distance that counts two per straight step.
    PASTIME_WEIGHTS lists how often each pastime is drawn for a monster or group that can do it.
    One draw for an argument uses up two monsters, so its weight is half its share.
"""

from __future__ import annotations

from aog.content.constants import ARGUING, GUARDING, PATROLLING, SLEEPING, WORKING

NEAR_DISTANCE = 12
PASTIME_WEIGHTS: dict[str, int] = {
    SLEEPING: 30,
    PATROLLING: 25,
    WORKING: 25,
    ARGUING: 5,
    GUARDING: 10,
}
