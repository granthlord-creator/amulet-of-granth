"""
Classes or Structs:
    EchoDeedEvent: Says that an Echo just did what only its class can do.

Purpose:
    This event lets the screen celebrate the great moment of each class Echo.
    A Warrior's certain kill and an Elementalist's fusion deserve more than a normal hit.
    The rules only say where it happened and never how it looks.

Description:
    EchoDeedEvent is a frozen slotted dataclass derived from BaseEvent.
    The class Echoes create it with the key of their class.
    EchoFeedback turns it into golden sand mixed with the colors of that class.
"""

from __future__ import annotations

from dataclasses import dataclass

from aog.core.base_event import BaseEvent
from aog.core.types import Point


@dataclass(frozen=True, slots=True)
class EchoDeedEvent(BaseEvent):
    kind: str
    tile: Point
    origin: Point | None = None
    way: tuple[Point, ...] = ()
