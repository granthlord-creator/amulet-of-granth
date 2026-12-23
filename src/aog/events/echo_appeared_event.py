"""
Classes or Structs:
    EchoAppearedEvent: Frozen event sent when an Echo starts to replay rewound turns.

Purpose:
    This module defines the event sent when an Echo starts to replay rewound turns.
    A swirl of light around the Echo is driven by it.
    Subscribers react to it without the game rules knowing they exist.

Description:
    EchoAppearedEvent is a frozen slotted dataclass derived from BaseEvent.
    It carries eid and turns as plain values so it can cross threads safely.
    It is collected by EchoSystem and published on the EventBus by the game session.
"""

from __future__ import annotations

from dataclasses import dataclass

from aog.core.base_event import BaseEvent


@dataclass(frozen=True, slots=True)
class EchoAppearedEvent(BaseEvent):
    eid: int
    turns: int
