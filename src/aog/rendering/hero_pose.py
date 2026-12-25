"""
Classes or Structs:
    HeroPose: How the hero holds the arms.

Purpose:
    The hero should look busy while casting a spell or throwing a bomb.
    This small set of poses is shared by the observers that ask for them and by the painter.
    Standing is the pose for everything else.

Description:
    HeroPose is an Enum with one member per drawn pose.
    EntityVisual keeps the current pose and counts down until the arms fall again.
    The HeroPainter draws the arms for each member.
"""

from __future__ import annotations

from enum import Enum

POSE_TIME = 0.45


class HeroPose(Enum):
    STAND = "stand"
    CAST = "cast"
    THROW = "throw"
