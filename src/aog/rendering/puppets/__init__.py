"""
Classes or Structs:
    None

Purpose:
    This package makes the figures on the map move.
    It cuts each picture into parts and puts them together again in another pose.
    Nothing in here touches the rules, so rewinding and saving stay exact.

Description:
    The PuppetBook is the door to the package for the renderers.
    Observers only start a Motion on a Performance.
    PlanBook tells them how long a blow takes to land.
"""

from __future__ import annotations

from aog.rendering.puppets.motion import Motion
from aog.rendering.puppets.performance import Performance
from aog.rendering.puppets.sprite_look import SpriteLook

__all__ = ["Motion", "Performance", "SpriteLook"]
