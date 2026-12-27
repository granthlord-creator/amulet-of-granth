"""
Classes or Structs:
    ElementReactedEvent: Event published when two elements meet on one enemy.

Purpose:
    This module lets the screen show a reaction without knowing its rules.
    Each of the five reactions has its own word and picture.
    The first element is included, because wind spreads exactly that one.

Description:
    ElementReactedEvent is a frozen slotted dataclass derived from BaseEvent.
    It is published before the damage of the reaction and of the hit that caused it.
    The reached tuple holds the other enemies that the reaction touched.
"""

from __future__ import annotations

from dataclasses import dataclass

from aog.core.base_event import BaseEvent


@dataclass(frozen=True, slots=True)
class ElementReactedEvent(BaseEvent):
    eid: int
    first: str
    second: str
    reached: tuple[int, ...] = ()
