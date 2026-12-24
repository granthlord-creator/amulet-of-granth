"""
Classes or Structs:
    ActionRefusedEvent: Frozen event sent when the game turns down what the player asked for.

Purpose:
    This module defines the event sent when an action is refused.
    A full bag, a missing target and an empty hourglass all end up here.
    The sound feedback answers it with a dull knock.

Description:
    ActionRefusedEvent is a frozen slotted dataclass derived from BaseEvent.
    It carries the reason that is shown above the player.
    It is published by GameSession and never becomes part of the timeline.
"""

from __future__ import annotations

from dataclasses import dataclass

from aog.core.base_event import BaseEvent


@dataclass(frozen=True, slots=True)
class ActionRefusedEvent(BaseEvent):
    reason: str
