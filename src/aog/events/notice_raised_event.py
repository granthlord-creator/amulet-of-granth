"""
Classes or Structs:
    NoticeRaisedEvent: Frozen event sent when the interface wants to tell the player something
        short.

Purpose:
    This module defines the event sent when the interface wants to tell the player something short.
    Messages such as Bag is full float above the player for a moment.
    Subscribers react to it without the game rules knowing they exist.

Description:
    NoticeRaisedEvent is a frozen slotted dataclass derived from BaseEvent.
    It carries text and color as plain values so it can cross threads safely.
    It is collected by the playing state and its helpers and published on the EventBus by the game
    session.
"""

from __future__ import annotations

from dataclasses import dataclass

from aog.core.base_event import BaseEvent


@dataclass(frozen=True, slots=True)
class NoticeRaisedEvent(BaseEvent):
    text: str
    color: tuple[int, int, int]
