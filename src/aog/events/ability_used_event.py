"""
Classes or Structs:
    AbilityUsedEvent: Event published when a class ability begins.

Purpose:
    This event tells the interface which ability the following events belong to.
    Blows and statuses look alike in the event list, so a picture could not tell them apart.
    The rules never read it, so it exists only for the picture.

Description:
    AbilityUsedEvent is a frozen slotted dataclass derived from BaseEvent.
    It names the user, the ability and the aimed tile, if there is one.
    UseAbilityCommand and EchoPerformer add it just before the ability acts.
"""

from __future__ import annotations

from dataclasses import dataclass

from aog.core.base_event import BaseEvent
from aog.core.types import Point


@dataclass(frozen=True, slots=True)
class AbilityUsedEvent(BaseEvent):
    eid: int
    ability: str
    tile: Point | None = None
