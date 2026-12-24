"""
Classes or Structs:
    FlashLight: A short burst of light from a hit, a spell or a level-up.

Purpose:
    This module lets big moments light up the room for an instant.
    A fireball should be seen on the walls and not only where it lands.
    The flash fades quickly, so it never hides what is happening.

Description:
    FlashLight is a mutable slotted dataclass with a centre in world pixels and a reach in tiles.
    The strength property falls from one to zero, fast at first and slower at the end.
    EffectsLayer ages it and the light collector turns it into a light source.
"""

from __future__ import annotations

from dataclasses import dataclass

from aog.core.types import Color


@dataclass(slots=True)
class FlashLight:
    x: float
    y: float
    color: Color
    reach: float
    life: float
    max_life: float

    @property
    def strength(self) -> float:
        return max(0.0, self.life / self.max_life) ** 1.5
