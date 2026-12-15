"""
Classes or Structs:
    LevelGainedEvent: Frozen event sent when the player reaches a new experience level.

Purpose:
    This module defines the event sent when the player reaches a new experience level.
    The interface shows a level banner with the stat gained.
    Subscribers react to it without the game rules knowing they exist.

Description:
    LevelGainedEvent is a frozen slotted dataclass derived from BaseEvent.
    It carries eid, level and stat as plain values so it can cross threads safely.
    It is collected by ExperienceSystem and published on the EventBus by the game session.
"""

from __future__ import annotations

from dataclasses import dataclass

from aog.core.base_event import BaseEvent


@dataclass(frozen=True, slots=True)
class LevelGainedEvent(BaseEvent):
    eid: int
    level: int
    stat: str
