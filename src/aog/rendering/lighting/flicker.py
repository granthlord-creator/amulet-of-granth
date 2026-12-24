"""
Classes or Structs:
    None

Purpose:
    This module gives flames their restless light.
    A torch that never changes looks like a lamp, and one that jumps at random looks broken.
    One shared rhythm keeps every flame in the game alike.

Description:
    The flicker function adds three sine waves whose speeds never line up.
    The phase shifts the rhythm, so neighbouring flames move apart from each other.
    It is a pure function of the frame clock and stores nothing.
"""

from __future__ import annotations

import math


def flicker(clock: float, phase: float, amount: float) -> float:
    """Strength around one that never leaves one plus or minus the amount."""
    wave = (
        math.sin(clock * 5.3 + phase)
        + 0.6 * math.sin(clock * 11.7 + phase * 2.3)
        + 0.4 * math.sin(clock * 19.1 + phase * 3.1)
    )
    return 1 + amount * wave / 2
