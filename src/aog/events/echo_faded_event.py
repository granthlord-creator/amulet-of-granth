"""
Classes or Structs:
    EchoFadedEvent: Frozen event sent when an Echo is over or was cut down.

Purpose:
    This module defines the event sent when an Echo is over or was cut down.
    A burst of light where the Echo stood is driven by it.
    It is separate from a real death, so it plays no death sound and leaves no blood.

Description:
    EchoFadedEvent is a frozen slotted dataclass derived from BaseEvent.
    It carries only the eid as a plain value so it can cross threads safely.
    It is collected by EchoSystem or DeathSystem and published by the game session.
"""

from __future__ import annotations

from dataclasses import dataclass

from aog.core.base_event import BaseEvent


@dataclass(frozen=True, slots=True)
class EchoFadedEvent(BaseEvent):
    eid: int
