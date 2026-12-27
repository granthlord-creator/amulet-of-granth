"""
Classes or Structs:
    BombExplodedEvent: Says where a thrown bomb went off.

Purpose:
    This event lets the screen and the speakers show an explosion.
    The rules that deal the damage stay free of any effects code.
    Other systems can react to bombs without knowing who threw them.

Description:
    BombExplodedEvent is a frozen slotted dataclass derived from BaseEvent.
    BombZoneEffect creates it when the fuse runs out.
    ProjectileFeedback draws the blast and ProjectileSoundFeedback plays it.
"""
from __future__ import annotations

from dataclasses import dataclass

from aog.core.base_event import BaseEvent
from aog.core.types import Color


@dataclass(frozen=True, slots=True)
class BombExplodedEvent(BaseEvent):
    x: int
    y: int
    radius: int
    color: Color
