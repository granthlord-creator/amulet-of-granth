"""
Classes or Structs:
    Motion: What a figure on the map is doing right now.

Purpose:
    Figures on the map should look alive instead of sliding around as one picture.
    This list names everything that a figure can be seen doing.
    It is shared by the observers that ask for a motion and by the bodies that show it.

Description:
    Motion is an Enum with one member per kind of movement.
    Standing and walking are found out by the Performance itself.
    All others are started by an event, such as a hit.
"""

from __future__ import annotations

from enum import Enum, auto


class Motion(Enum):
    STAND = auto()
    WALK = auto()
    STRIKE = auto()
    SHOOT = auto()
    CAST = auto()
    THROW = auto()
    HURT = auto()
    FALL = auto()
    # An archer pulls the string and waits, lets go, or does both in one go.
    AIM = auto()
    LOOSE = auto()
    BOW = auto()
    # Moves of the hero that belong to abilities.
    SPIN = auto()
    SMASH = auto()
    THRUST = auto()
    BASH = auto()
    PALM = auto()
    FLURRY = auto()
    LEAP = auto()
    STEP = auto()
    GUARD = auto()
    ROAR = auto()
    HEAVE = auto()
    HURL = auto()
    DRAW = auto()
    TEND = auto()
    RAIN = auto()
