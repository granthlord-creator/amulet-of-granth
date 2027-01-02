"""
Classes or Structs:
    None

Purpose:
    This module keeps the numbers that all puppets share.
    The size of the drawing board and the names of the parts must be the same for every body.
    Times are short, because an animation must never make the player wait.

Description:
    Lengths are in seconds and places are in art pixels, two of which make one screen pixel
    pair.
    ORDER lists the parts from back to front.
    A part that is not in a puppet is simply skipped.
"""

from __future__ import annotations

BOARD = 72
FOOT_X, FOOT_Y = 36, 56
# The corner of a tile on the board; the feet stand on its lower edge.
TILE_LEFT, TILE_TOP = FOOT_X - 8, FOOT_Y - 16
TURN_STEP = 5
FRAMES_PER_SECOND = 30
MAX_FRAMES = 900
MAX_HEROES = 24
LEAD, HEAVY_LEAD = 0.07, 0.12
STRIKE_TIME, HEAVY_STRIKE_TIME = 0.34, 0.6
CAST_TIME, THROW_TIME, SHOOT_TIME, HURT_TIME = 0.42, 0.34, 0.36, 0.26
FALL_TIME = 0.22
# How long an archer pulls the string, when it lets go of it, and how long it sings.
PULL_TIME, BOW_LEAD, LOOSE_TIME = 0.1, 0.18, 0.3
# Feet never run faster than this many tiles a second, however fast the figure moves.
GAIT_LIMIT = 4.5
# A blow that lands this soon after a figure began to act does not interrupt it.
BUSY_TIME = 0.3
HAND, SHIELD, PACK = "hand", "shield", "pack"
BODY, HEAD, ARM_LEFT, ARM_RIGHT = "body", "head", "arm_left", "arm_right"
LEG_LEFT, LEG_RIGHT, TAIL, NECK = "leg_left", "leg_right", "tail", "neck"
WING_LEFT, WING_RIGHT, CAPE = "wing_left", "wing_right", "cape"
BACK_NEAR, BACK_FAR = "back_near", "back_far"
FRONT_NEAR, FRONT_FAR = "front_near", "front_far"
EAR_LEFT, EAR_RIGHT = "ear_left", "ear_right"
ORDER = (
    CAPE,
    WING_LEFT,
    WING_RIGHT,
    TAIL,
    BACK_FAR,
    FRONT_FAR,
    BACK_NEAR,
    FRONT_NEAR,
    LEG_LEFT,
    LEG_RIGHT,
    BODY,
    NECK,
    EAR_LEFT,
    EAR_RIGHT,
    HEAD,
    ARM_LEFT,
    ARM_RIGHT,
    PACK,
    SHIELD,
    HAND,
)
SWEEP_COLOR = (255, 246, 226)
