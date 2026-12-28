"""
Classes or Structs:
    ShadowStruckEvent: Says where a copy of the Monk stood and whom it struck.

Purpose:
    This event lets the screen show several copies of the Echo at the same time.
    The rules only know one Echo, which jumps from enemy to enemy in an instant.
    Without the event only the last of the copies could ever be seen.

Description:
    ShadowStruckEvent is a frozen slotted dataclass derived from BaseEvent.
    ThousandFists creates one for every copy, just before its blow.
    EchoFeedback leaves an afterimage of the Echo on the tile.
"""

from __future__ import annotations

from dataclasses import dataclass

from aog.core.base_event import BaseEvent


@dataclass(frozen=True, slots=True)
class ShadowStruckEvent(BaseEvent):
    x: int
    y: int
    target: int
