"""
Classes or Structs:
    None

Purpose:
    This module names the reasons the player's autopilot can stop.
    The interface turns each reason into a short floating message.
    Keeping them as constants avoids typos between the strategy and the interface.

Description:
    STOP_ENEMY, STOP_ITEM, STOP_DONE, STOP_BLOCKED and STOP_HINT are plain string constants.
    AutoExploreStrategy returns them in an AutoDecision, except STOP_HINT, which AutoPilot adds.
    UNREACHABLE_PATH_LENGTH ranks enemies that cannot be reached at all.
"""

from __future__ import annotations

STOP_ENEMY = "enemy"
STOP_ITEM = "item"
STOP_DONE = "done"
STOP_BLOCKED = "blocked"
STOP_HINT = "hint"
UNREACHABLE_PATH_LENGTH = 10**6
