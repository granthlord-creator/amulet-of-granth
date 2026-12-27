"""
Classes or Structs:
    EffectSheet: Everything one effect is made of.

Purpose:
    A spell or an ability is shown by several tracks and links that play together.
    This record groups them with the rules for hitting more than one creature.
    Observers ask it for the parts of one anchor instead of reading files.

Description:
    EffectSheet is a frozen slotted dataclass that the EffectBook builds once.
    Stagger is the wait between chained victims, and pace the time per tile along a line.
    The of method filters the tracks by the point they are attached to.
"""

from __future__ import annotations

from dataclasses import dataclass

from aog.effects.vfx.effect_link import EffectLink
from aog.effects.vfx.effect_track import EffectTrack


@dataclass(frozen=True, slots=True)
class EffectSheet:
    key: str
    tracks: tuple[EffectTrack, ...]
    links: tuple[EffectLink, ...] = ()
    hit: float = 0.0
    stagger: float = 0.0
    rate: float = 1.0
    pace: float = 0.0
    reach_delay: float = 0.0
    turns: bool = False
    others_only: bool = False

    def of(self, anchor: str) -> tuple[EffectTrack, ...]:
        return tuple(track for track in self.tracks if track.anchor == anchor)
