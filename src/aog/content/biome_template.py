"""
Classes or Structs:
    LayoutChoice: Frozen weighted entry naming a layout generator and its floor range.
    BiomeTemplate: Frozen description of a biome's look, layouts, vaults and decor.

Purpose:
    This module describes the themed regions the dungeon is built from.
    A biome decides which layouts may appear on which floors and how the tiles are coloured.
    Level generation and tile painting both read from these templates.

Description:
    BiomeTemplate is a frozen slotted dataclass loaded from biomes json.
    Each LayoutChoice gives a generator name, a weight and the first and last floor it may appear
    on.
    The layout_names table names each layout, and base is the biome whose furniture it borrows.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from aog.content.light_template import LightTemplate
from aog.core.types import Color


@dataclass(frozen=True, slots=True)
class LayoutChoice:
    name: str
    weight: int
    min_floor: int
    max_floor: int


@dataclass(frozen=True, slots=True)
class BiomeTemplate:
    key: str
    name: str
    theme: str
    floor: Color
    wall: Color
    obstacle: str
    obstacle_density: float
    layouts: tuple[LayoutChoice, ...] = (LayoutChoice("rooms", 1, 1, 99),)
    layout_names: dict[str, str] = field(default_factory=dict)
    vaults: tuple[str, ...] = ()
    vault_count: tuple[int, int] = (1, 3)
    regions: tuple[str, ...] = ()
    decor: tuple[int, ...] = (1,)
    decor_density: float = 0.03
    light: LightTemplate = LightTemplate()
    branch: str = "dungeon"
    restless: bool = False
    coffins: tuple[int, int] = (0, 0)
    wall_style: str = "brick"
    floor_style: str = "flags"
    accent: Color = (150, 150, 150)
    base: str = ""

    def layouts_for_floor(self, floor: int) -> list[LayoutChoice]:
        return [c for c in self.layouts if c.min_floor <= floor <= c.max_floor]
