"""
Classes or Structs:
    None

Purpose:
    This module holds the numbers of Grumhold's fight and of braziers.
    Keeping them together makes the fight easy to balance.
    Rules, the monster brain and the renderers share the same zone names.

Description:
    Turn counts are whole game turns, and shares are percentages.
    The club and coal keys name the ground zones their effects are registered under.
    Cooldown keys start with cd_ like those of monster spells, so the interface skips them.
"""

from __future__ import annotations

SLAM_ZONE, COALS_ZONE = "boss_slam", "boss_coals"
SLAM_COLOR, COALS_COLOR = (235, 70, 50), (255, 120, 30)
SLAM_TURNS = 2
SLAM_PCT = 250
SLAM_COOLDOWN = 7
COALS_TURNS = 4
COALS_POWER = 3
COALS_SPREAD = 2
COALS_MONSTER_POWER = 4
CHARRED_TURNS = 12
BURN_TURNS = 3
ENRAGE_HEALTH_PCT = 50
ENRAGE_SPEED_PCT = 30
SMASH_COOLDOWN = 8
SMASH_RANGE = 5
SLAM_KEY, SMASH_KEY = "cd_slam", "cd_smash"
