"""
Classes or Structs:
    NoiseShriekedEvent: Frozen event sent when a Scroll of Noise wakes the whole floor.

Purpose:
    This module defines the event sent when a Scroll of Noise wakes the whole floor.
    Expanding rings and a strong shake sell the deafening shriek.
    Subscribers react to it without the game rules knowing they exist.

Description:
    NoiseShriekedEvent is a frozen slotted dataclass derived from BaseEvent.
    It carries eid as plain values so it can cross threads safely.
    It is collected by NoiseEffect and published on the EventBus by the game session.
"""

from __future__ import annotations

from dataclasses import dataclass

from aog.core.base_event import BaseEvent


@dataclass(frozen=True, slots=True)
class NoiseShriekedEvent(BaseEvent):
    eid: int
