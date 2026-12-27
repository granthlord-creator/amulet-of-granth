"""
Classes or Structs:
    ShockRing: An expanding ring drawn on deaths, cleaves, level-ups and spells.

Purpose:
    This module gives big moments a visible shock wave.
    Rings grow outwards and thin out as they fade.
    Several rings can be staggered for an even bigger blast.

Description:
    ShockRing is a mutable slotted dataclass with a centre in world pixels and a remaining life.
    The progress property runs from zero to one over the default ring lifetime.
    EffectsLayer steps the rings and the effects renderer draws them.
"""

from __future__ import annotations

from dataclasses import dataclass

from aog.effects.constants import RING_LIFE


@dataclass(slots=True)
class ShockRing:
    x: float
    y: float
    life: float = RING_LIFE

    @property
    def progress(self) -> float:
        return 1 - self.life / RING_LIFE
