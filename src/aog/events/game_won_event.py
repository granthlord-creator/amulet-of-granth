"""
Classes or Structs:
    GameWonEvent: Frozen event sent when the last floor is cleared of monsters.

Purpose:
    This module defines the event sent when the last floor is cleared of monsters.
    The interface shows the victory banner and screen.
    Subscribers react to it without the game rules knowing they exist.

Description:
    GameWonEvent is a frozen slotted dataclass derived from BaseEvent.
    It carries no fields because the event itself is the whole message.
    It is collected by TimeSystem and published on the EventBus by the game session.
"""

from __future__ import annotations

from dataclasses import dataclass

from aog.core.base_event import BaseEvent


@dataclass(frozen=True, slots=True)
class GameWonEvent(BaseEvent):
    """No data: the event itself is the message."""
