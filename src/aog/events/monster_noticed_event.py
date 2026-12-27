"""
Classes or Structs:
    MonsterNoticedEvent: Frozen event sent when a monster becomes aware of the player.

Purpose:
    This module defines the event sent when a monster becomes aware of the player.
    An exclamation mark warns that the monster is coming.
    Subscribers react to it without the game rules knowing they exist.

Description:
    MonsterNoticedEvent is a frozen slotted dataclass derived from BaseEvent.
    It carries eid as plain values so it can cross threads safely.
    It is collected by TimeSystem and published on the EventBus by the game session.
"""

from __future__ import annotations

from dataclasses import dataclass

from aog.core.base_event import BaseEvent


@dataclass(frozen=True, slots=True)
class MonsterNoticedEvent(BaseEvent):
    eid: int
