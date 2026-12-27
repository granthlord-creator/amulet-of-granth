"""
Classes or Structs:
    None

Purpose:
    This module holds the numbers of the Ranger and the names of their conditions.
    Distances are in tiles, times in turns and shares in percent of one normal shot.
    Changing a number here changes the rule, its preview and its tests.

Description:
    The keys are also the names of buffs, so the interface can look them up.
    LONG_FROM is the last distance without a bonus, and LONG_STEPS more tiles still add to it.
    Numbers that belong to a single ability live here too, next to the ones they compete with.
"""

from __future__ import annotations

LONG_FROM, LONG_STEPS = 3, 5

BLINDED = "blinded"
BLIND_TURNS, BLIND_BOSS_TURNS = 3, 2
FALCON_MARK = "falcon_mark"
FALCON_MARK_TURNS = 10

DISENGAGE_SHARE = 50
LEAP_BACK = 3
LIGHT_FEET = "light_feet"
LIGHT_FEET_TURNS = 3

VOLLEY_SHARE = 75
VOLLEY_RADIUS = 1
# An arrow lands in the middle of a turn, so the rest of that turn comes on top.
# Bosses and unshaken Champions halve it, which leaves them the rest and one full turn.
PIN_TURNS = 4
BOUNCES, BOUNCE_REACH, BOUNCE_SHARE = 2, 3, 50
DRIVE_TILES, DRIVE_SLOW_TURNS = 3, 3
DRIVE_STUN_TURNS = 1

SKIRMISH = "skirmish"
SKIRMISH_REST = "skirmish_rest"
SKIRMISH_REST_TURNS = 3
SKIRMISH_TIME_PCT = 50

FLETCHER_LOW = 20
