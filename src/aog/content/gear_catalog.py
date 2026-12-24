"""
Classes or Structs:
    GearMaterial: Frozen description of one material, such as iron or silk.
    GearBase: Frozen description of one kind of gear, such as a sword or a hood.
    GearCatalog: Frozen lookup of the item keys for every base and material tier.

Purpose:
    This module describes gear as a base made of a material.
    One line of data then covers a base in every material, now and in later branches.
    Loot asks the catalog for a base and a tier and gets the matching items back.

Description:
    All three are frozen slotted dataclasses filled from gear json.
    Numbers under tiers hold one value per tier, and fixed holds what no material changes.
    A tier can offer several materials, as the last one does.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from aog.core.types import Color


@dataclass(frozen=True, slots=True)
class GearMaterial:
    key: str
    name: str
    tier: int
    families: tuple[str, ...]
    color: Color
    max_enchant: int = 0
    swing_pct: int = 100
    noise_pct: int = 100


@dataclass(frozen=True, slots=True)
class GearBase:
    key: str
    name: str
    kind: str
    style: str
    family: str
    weight: int
    tiers: dict[str, tuple[int, ...]]
    fixed: dict[str, Any]


@dataclass(frozen=True, slots=True)
class GearCatalog:
    bases: tuple[GearBase, ...] = ()
    keys: dict[tuple[str, int], tuple[str, ...]] = field(default_factory=dict)
