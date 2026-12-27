"""
Classes or Structs:
    MonsterSpokeEvent: Frozen event sent when a monster says something the player can hear.

Purpose:
    This module defines the event sent when a monster says something the player can hear.
    The words float over the speaker, so the player knows who is talking.
    Subscribers react to it without the game rules knowing they exist.

Description:
    MonsterSpokeEvent is a frozen slotted dataclass derived from BaseEvent.
    It carries eid and text as plain values so it can cross threads safely.
    PastimeSystem adds it to the turn's events, which the game session publishes.
"""

from __future__ import annotations

from dataclasses import dataclass

from aog.core.base_event import BaseEvent


@dataclass(frozen=True, slots=True)
class MonsterSpokeEvent(BaseEvent):
    eid: int
    text: str
