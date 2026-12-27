"""
Classes or Structs:
    QueenActedEvent: The Queen did something that can be seen and heard.

Purpose:
    This event tells the outside world what the Queen just did and where.
    It covers landed attacks, the moving barrier, the rising veil and her burial.
    Sound and particles can answer without the rules knowing them.

Description:
    QueenActedEvent is a frozen dataclass sent through the EventBus.
    The court rules create it with one of the act names from their constants.
    It carries plain values only, so it is safe to keep.
"""

from __future__ import annotations

from dataclasses import dataclass

from aog.core.base_event import BaseEvent
from aog.core.types import Point


@dataclass(frozen=True, slots=True)
class QueenActedEvent(BaseEvent):
    eid: int
    act: str
    tiles: tuple[Point, ...] = ()
