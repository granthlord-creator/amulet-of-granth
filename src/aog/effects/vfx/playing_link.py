"""
Classes or Structs:
    PlayingLink: One stream or bolt that is running between two anchors.

Purpose:
    A link joins two creatures that may both move while it is drawn.
    This record keeps the two anchors and the time since the effect began.
    The renderer works out the shape from them on every frame.

Description:
    PlayingLink is a mutable slotted dataclass that shares its EffectLink.
    Age counts from the first moment of the link and is negative while it waits.
    Done tells the stage when to forget it.
"""

from __future__ import annotations

from dataclasses import dataclass

from aog.effects.vfx.anchor import Anchor
from aog.effects.vfx.effect_link import EffectLink


@dataclass(slots=True)
class PlayingLink:
    link: EffectLink
    source: Anchor
    goal: Anchor
    age: float

    @property
    def done(self) -> bool:
        return self.age >= self.link.life
