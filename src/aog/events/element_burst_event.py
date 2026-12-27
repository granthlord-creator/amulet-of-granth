"""
Classes or Structs:
    ElementBurstEvent: Event published when Elemental Burst goes off around a tile.

Purpose:
    This module tells the screen which element burst and where.
    The same button looks like fire, ice or wind depending on the next element.
    A Conduit makes the burst go off in two places at once.

Description:
    ElementBurstEvent is a frozen slotted dataclass derived from BaseEvent.
    One event is published for every centre of the burst.
    It says nothing about victims, which have their own events.
"""

from __future__ import annotations

from dataclasses import dataclass

from aog.core.base_event import BaseEvent
from aog.core.types import Point


@dataclass(frozen=True, slots=True)
class ElementBurstEvent(BaseEvent):
    eid: int
    element: str
    center: Point
