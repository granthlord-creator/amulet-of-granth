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
MAX_RETREATS = 2

FLEE_HEALTH_PCT = 30
FLEE_TURNS = 10
FRIEND_RANGE = 10
FRIEND_GROUP_RANGE = 4
MAX_FRIENDS = 2
PACK_RANGE = 4

CALL_RANGE = 8
GUARD_RANGE = 8
TURN_ACTIONS = 3
FLUTTER_STEPS = 2

SMALL_SLIME = "small_slime"
SPLIT_HURT_PCT = 40

BOMB_RANGE = 6
BOMB_COOLDOWN = 5
BOMB_KEY = "cd_bomb"

GOBLIN_TAG = "goblin"
MEND_RANGE = 5
MEND_BELOW_PCT = 70
MEND_PCT = 35
MEND_COOLDOWN = 4
MEND_KEY = "cd_mend"
DRUM_RANGE = 6

OGRE_SLAM_PCT = 150
OGRE_SLAM_COOLDOWN = 5

TOLL_RANGE = 8
TOLL_COOLDOWN = 5
TOLL_KEY = "cd_toll"

FEED_BELOW_PCT = 60
FEED_PCT = 40
FEED_RANGE = 5

PHASE_DETOUR = 2

NET_FRIENDS_RANGE = 7
WEB_RANGE = 7
WEB_COOLDOWN = 8
WEB_KEY = "cd_web"
GRIEF_RANGE = 5
MOURNER_SHY = 3
COLLECT_RANGE = 6
MOST_MEALS = 3
MEAL_HEALTH_PCT = 25
MEAL_ATTACK = 2
