"""
Classes or Structs:
    LightTemplate: Frozen light and air colours of a biome.

Purpose:
    This module lets every biome have its own light without touching code.
    A burned fortress glows orange, while an ice cave is blue and still.
    Designers can tune the mood in the biomes file.

Description:
    LightTemplate is a frozen slotted dataclass loaded from the light block in biomes json.
    Fields ending in deep are reached on the biome's last floor, and floors between are blended.
    In these colours 128 leaves the picture unchanged, and torches is a share from zero to one.
"""

from __future__ import annotations

from dataclasses import dataclass

from aog.core.types import Color


@dataclass(frozen=True, slots=True)
class LightTemplate:
    ambient: Color = (76, 72, 82)
    ambient_deep: Color = (62, 56, 66)
    hero: Color = (84, 70, 48)
    torch: Color = (110, 68, 28)
    torch_deep: Color = (110, 68, 28)
    torches: float = 0.6
    torches_deep: float = 0.6
    drift: str = "ash"
