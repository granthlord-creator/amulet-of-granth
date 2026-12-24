"""
Classes or Structs:
    GameSavedEvent: Frozen event sent when the current run is written to disk.

Purpose:
    This module defines the event sent when the current run is written to disk.
    The interface confirms the save with a short banner.
    Subscribers react to it without the game rules knowing they exist.

Description:
    GameSavedEvent is a frozen slotted dataclass derived from BaseEvent.
    It carries no fields because the event itself is the whole message.
    It is collected by GameSession and published on the EventBus by the game session.
"""

from __future__ import annotations

from dataclasses import dataclass

from aog.core.base_event import BaseEvent


@dataclass(frozen=True, slots=True)
class GameSavedEvent(BaseEvent):
    """No data: the event itself is the message."""
