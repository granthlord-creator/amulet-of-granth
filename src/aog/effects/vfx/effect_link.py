"""
Classes or Structs:
    EffectLink: A stream or a bolt drawn between two moving points of an effect.

Purpose:
    Blood drawn to a warlock and lightning between foes have no fixed length.
    They cannot be a sprite, so this record describes how to draw them live.
    The numbers come from the drawn effect, which keeps the timing the same.

Description:
    EffectLink is a frozen slotted dataclass filled from effects.json.
    Head and tail say, frame by frame, how far along the way a stream reaches.
    Who tells whether it is drawn once, to the first victim, to each one or to the next in a chain.
"""

from __future__ import annotations

from dataclasses import dataclass

from aog.core.types import Color

FLUID = "fluid"
BOLT = "bolt"
CHAIN = "chain"


@dataclass(frozen=True, slots=True)
class EffectLink:
    kind: str
    source: str
    goal: str
    who: str
    start: float
    life: float
    width: float
    bend: float
    seed: int
    palette: tuple[Color, ...]
    head: tuple[float, ...] = ()
    tail: tuple[float, ...] = ()
