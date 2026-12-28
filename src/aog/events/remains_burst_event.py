"""
Classes or Structs:
    RemainsBurstEvent: Says where the swollen remains of a volatile Champion burst.

Purpose:
    This event lets the player hear the burst even when they got away in time.
    The rules that weaken the hero stay free of any sound code.
    Subscribers react to it without knowing which Champion died.

Description:
    RemainsBurstEvent is a frozen slotted dataclass derived from BaseEvent.
    BurstZoneEffect creates it when the zone runs out.
    ChampionSoundFeedback plays it at the tile it names.
"""

from __future__ import annotations

from dataclasses import dataclass

from aog.core.base_event import BaseEvent


@dataclass(frozen=True, slots=True)
class RemainsBurstEvent(BaseEvent):
    x: int
    y: int
