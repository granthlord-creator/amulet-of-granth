"""
Classes or Structs:
    EntityDiedEvent: Frozen event sent when an entity's health reaches zero.

Purpose:
    This module defines the event sent when an entity's health reaches zero.
    Death bursts, blood decals and the death screen all start from it.
    Subscribers react to it without the game rules knowing they exist.

Description:
    EntityDiedEvent is a frozen slotted dataclass derived from BaseEvent.
    It carries eid as plain values so it can cross threads safely.
    It is collected by DeathSystem and published on the EventBus by the game session.
"""

from __future__ import annotations

from dataclasses import dataclass

from aog.core.base_event import BaseEvent


@dataclass(frozen=True, slots=True)
class EntityDiedEvent(BaseEvent):
    eid: int
