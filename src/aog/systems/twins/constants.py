"""
Classes or Structs:
    None

Purpose:
    This module names the numbers behind the Grave Twins.
    They decide how long the hero has to bring down the second twin.
    They sit together, so the fight is easy to tune.

Description:
    RETURN_TURNS is one higher than the turns a player counts, like the bones of a Bone Knight.
    The health is a share of the twin's full health.
    The colour marks the tile where a fallen twin will rise.
"""

from __future__ import annotations

TWIN_ZONE = "twin_return"
RETURN_TURNS = 4
RETURN_HEALTH_PCT = 50
RETURN_COLOR = (126, 152, 196)
