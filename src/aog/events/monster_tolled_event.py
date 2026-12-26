"""
Classes or Structs:
    MonsterTolledEvent: A priest rang its handbell over the dead.

Purpose:
    This module announces the most important sound of the Crypts.
    The player must know at once that bodies nearby are getting up.
    Rules publish it without knowing who plays the bell.

Description:
    MonsterTolledEvent is a frozen dataclass that carries the ringer's entity id.
    Feedback for sound and effects observes it through the EventBus.
    It holds plain numbers only, so it is safe to pass between threads.
"""

from __future__ import annotations

from dataclasses import dataclass

from aog.core.base_event import BaseEvent


@dataclass(frozen=True, slots=True)
class MonsterTolledEvent(BaseEvent):
    eid: int
