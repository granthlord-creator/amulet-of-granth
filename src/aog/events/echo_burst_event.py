"""
Classes or Structs:
    EchoBurstEvent: Says that an Echo burst and what it was made of.

Purpose:
    This event lets the screen and the speakers show the end of a bursting Echo.
    A Blood Warlock's Echo is full of blood and an Alchemist's is a flask.
    The rules that deal the damage stay free of any effects code.

Description:
    EchoBurstEvent is a frozen slotted dataclass derived from BaseEvent.
    The class Echoes create it, with the center, the reach and the color of the burst.
    EchoFeedback draws the burst and ProjectileSoundFeedback plays it.
"""

from __future__ import annotations

from dataclasses import dataclass

from aog.core.base_event import BaseEvent
from aog.core.types import Color


@dataclass(frozen=True, slots=True)
class EchoBurstEvent(BaseEvent):
    x: int
    y: int
    radius: int
    color: Color
    kind: str
