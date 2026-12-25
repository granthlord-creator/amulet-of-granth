"""
Classes or Structs:
    Stain: Blood that stays on the floor after a wound.

Purpose:
    A fight should leave its marks on the dungeon.
    A stain is the last frame of a splash, kept in the colour of whoever bled.
    It remembers its turn, so rewinding that turn can take the blood back.

Description:
    Stain is a frozen slotted dataclass kept in a short list by the EffectStage.
    The renderer draws it with the same cached pictures as a running track.
    Old stains fall off the list when the floor grows too messy.
"""

from __future__ import annotations

from dataclasses import dataclass

from aog.core.types import Color
from aog.effects.vfx.effect_track import EffectTrack


@dataclass(frozen=True, slots=True)
class Stain:
    track: EffectTrack
    x: float
    y: float
    tint: Color | None
    mirrored: bool
    owner: int
    turn: int = 0
