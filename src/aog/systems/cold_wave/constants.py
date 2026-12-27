"""
Classes or Structs:
    None (constants only).

Purpose:
    This module holds the numbers of the Bone Priest's waves of cold.
    Reach, gaps and damage decide together how hard it is to walk through them.
    Changing them here changes the attack without touching its rules.

Description:
    The arm of the spiral is one tile wide and moves one tile outward per turn.
    WAVE_GAP is the distance between two turns of the arm, so there is always room between them.
    WAVE_TURNS counts one turn of warning and every step until the last cold is gone.
"""

from __future__ import annotations

from aog.core.types import Color

COLD_ZONE = "cold_wave"
COLD_COLOR: Color = (130, 200, 255)
WAVE_REACH = 6
WAVE_GAP = 4
# For so many turns after the first, new cold keeps coming out of the middle.
WAVE_BREATH = 6
WAVE_LAST_STEP = WAVE_REACH + WAVE_BREATH
WAVE_TURNS = WAVE_LAST_STEP + 1
WAVE_PCT = 150
WAVE_SLOW = 3
WAVE_CAST_RANGE = 7
WAVE_COOLDOWN = 18
WAVE_KEY = "cd_cold_wave"
