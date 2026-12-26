"""
Classes or Structs:
    SpellReleasedEvent: Event published when an instant spell takes effect.

Purpose:
    This event tells the interface that magic happened on certain tiles.
    Missiles and ground zones have events of their own, but instant spells had none.
    The rules never read it, so it exists only for the picture.

Description:
    SpellReleasedEvent is a frozen slotted dataclass derived from BaseEvent.
    It names the caster, the spell, the centre and every tile of the spell's area.
    DataSpell adds it to the command's events and the SpellFeedback Observer draws it.
"""

from __future__ import annotations

from dataclasses import dataclass

from aog.core.base_event import BaseEvent
from aog.core.types import Point


@dataclass(frozen=True, slots=True)
class SpellReleasedEvent(BaseEvent):
    eid: int
    spell: str
    center: Point
    tiles: tuple[Point, ...]
    origin: Point | None = None
