"""
Classes or Structs:
    TargetPreview: What an aimed attack would do if fired at the tile under the mouse.

Purpose:
    This module describes the line and area an aimed spell or shot would cover.
    The targeting overlay draws it so the player can see the path before committing.
    It also says whether the target is valid and why not when it is not.

Description:
    TargetPreview is a frozen slotted dataclass returned by every targeting provider.
    The path holds the flight tiles and the area holds tiles hit by a burst or zone.
    It is an immutable value, so the renderer can keep it without copying.
"""

from __future__ import annotations

from dataclasses import dataclass

from aog.core.types import Color, Point

AIM_COLOR: Color = (120, 220, 255)


@dataclass(frozen=True, slots=True)
class TargetPreview:
    path: tuple[Point, ...] = ()
    area: tuple[Point, ...] = ()
    valid: bool = False
    reason: str = ""
    color: Color = AIM_COLOR
    note: str = ""
