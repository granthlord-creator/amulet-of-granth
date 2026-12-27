"""
Classes or Structs:
    CleaveSwungEvent: Frozen event sent when the player uses the Cleave ability.

Purpose:
    This module defines the event sent when the player uses the Cleave ability.
    A ring of white sparks shows the sweep around the player.
    Subscribers react to it without the game rules knowing they exist.

Description:
    CleaveSwungEvent is a frozen slotted dataclass derived from BaseEvent.
    It carries eid as plain values so it can cross threads safely.
    It is collected by CleaveAbility and published on the EventBus by the game session.
"""

from __future__ import annotations

from dataclasses import dataclass

from aog.core.base_event import BaseEvent


@dataclass(frozen=True, slots=True)
class CleaveSwungEvent(BaseEvent):
    eid: int
