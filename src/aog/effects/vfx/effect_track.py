"""
Classes or Structs:
    EffectTrack: One animated sprite sheet of an effect and where it belongs.

Purpose:
    An effect is drawn in parts, because a real fight has any distance and number of foes.
    Each part says what it is attached to, on which layer it lies and when it starts.
    The record is immutable, so every copy of an effect shares it.

Description:
    EffectTrack is a frozen slotted dataclass filled from effects.json.
    Offset is the corner of a frame in art pixels, counted from the middle of the anchor's tile.
    The key and name together find the PNG file in the effects folder.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class EffectTrack:
    key: str
    name: str
    frames: int
    size: tuple[int, int]
    offset: tuple[int, int]
    anchor: str
    layer: str
    start: float = 0.0
    loop: bool = False
    fade: bool = False
    tinted: bool = False
    stain: bool = False
