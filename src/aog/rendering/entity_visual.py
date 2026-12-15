"""
Classes or Structs:
    EntityVisual: Smoothed on-screen state of one entity.

Purpose:
    This module separates where an entity is drawn from where it really is.
    Entities glide between tiles, lunge when attacking and flash white when hit.
    None of this touches the simulation, so rewind and replay stay exact.

Description:
    EntityVisual is a mutable slotted dataclass owned by the main thread.
    Tile coordinates are floats that ease towards the real position.
    The offset fields hold the lunge or knockback in pixels and decay every frame.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(slots=True)
class EntityVisual:
    px: float
    py: float
    ox: float = 0.0
    oy: float = 0.0
    flash: float = 0.0

    def push(self, dx: float, dy: float, amount: float) -> None:
        self.ox += dx * amount
        self.oy += dy * amount
