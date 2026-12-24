"""
Classes or Structs:
    FloatingText: A damage number or short label that rises and fades.

Purpose:
    This module shows numbers and words right where things happen.
    Damage, healing, misses and item names float up over the entity involved.
    Big hits pop in larger and then settle.

Description:
    FloatingText is a mutable slotted dataclass stepped once per frame by EffectsLayer.
    Its position is in world pixels so it moves with the map, not the screen.
    The fraction property tells the renderer how far through its life it is.
"""

from __future__ import annotations

from dataclasses import dataclass

from aog.core.types import Color


@dataclass(slots=True)
class FloatingText:
    x: float
    y: float
    text: str
    color: Color
    size: int
    life: float = 0.8
    max_life: float = 0.0

    def __post_init__(self) -> None:
        self.max_life = self.life

    @property
    def fraction(self) -> float:
        return self.life / self.max_life
