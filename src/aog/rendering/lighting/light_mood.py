"""
Classes or Structs:
    LightMood: Frozen light colours of one floor.

Purpose:
    This module makes a biome grow darker as the hero gets closer to its last floor.
    The music follows the same path, so sound and light build dread together.
    A floor's mood depends only on its number, so rewinding always brings back the same light.

Description:
    LightMood blends the shallow and deep colours of a biome's LightTemplate.
    The depth runs from zero on the biome's first floor to one on its last floor.
    The for_floor method is a small Factory that finds where the floor lies in its biome.
"""

from __future__ import annotations

from dataclasses import dataclass

from aog.content.content_registry import ContentRegistry
from aog.core.types import Color


@dataclass(frozen=True, slots=True)
class LightMood:
    depth: float
    ambient: Color
    hero: Color
    torch: Color
    torches: float
    drift: str

    @classmethod
    def for_floor(cls, content: ContentRegistry, floor: int) -> LightMood:
        biomes = [spec.biome for spec in content.floors]
        if floor > len(biomes):
            light = content.biome_of(floor).light
            return cls(
                0.0, light.ambient, light.hero, light.torch, light.torches, light.drift
            )
        index = min(max(floor, 1), len(biomes)) - 1
        first = last = index
        while first > 0 and biomes[first - 1] == biomes[index]:
            first -= 1
        while last + 1 < len(biomes) and biomes[last + 1] == biomes[index]:
            last += 1
        depth = (index - first) / max(1, last - first)
        light = content.biomes[content.biome_index(biomes[index])].light
        return cls(
            depth,
            cls._blend(light.ambient, light.ambient_deep, depth),
            light.hero,
            cls._blend(light.torch, light.torch_deep, depth),
            light.torches + (light.torches_deep - light.torches) * depth,
            light.drift,
        )

    @staticmethod
    def _blend(a: Color, b: Color, t: float) -> Color:
        red, green, blue = (round(m + (n - m) * t) for m, n in zip(a, b, strict=True))
        return red, green, blue
