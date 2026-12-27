"""
Classes or Structs:
    None (constants of the bones package).

Purpose:
    This module keeps the numbers of the rising dead in one place.
    The rules, the zone effect and the monster brain share them.
    Changing the delay therefore needs one edit only.

Description:
    BONE_PILE is the monster key a fallen knight has while it lies on the ground.
    RISE_TURNS counts the turn of the fall too, so the player gets three turns of their own.
    RISE_HEALTH_PCT is the share of its full health a risen monster has.
"""

from __future__ import annotations

BONE_PILE = "bone_pile"
BONES_NAME = "'s bones"
RISE_ZONE = "rising_bones"
RISE_COLOR = (150, 170, 215)
RISE_TURNS = 4
RISE_HEALTH_PCT = 50
