"""
Classes or Structs:
    None

Purpose:
    This package defines the immutable templates that game content is built from.
    Monsters, items, classes, biomes and floors are described once and shared by every run.
    It keeps the shape of content separate from the JSON files and from the rules that use it.

Description:
    The module re-exports every template dataclass and the ContentRegistry that holds them.
    Templates act as Flyweights, so entities store only a key that points at a template.
    The registry is built by ContentLoader and passed to systems through their constructors.
"""

from __future__ import annotations

from aog.content.appearance_tables import AppearanceTables, PotionLook
from aog.content.biome_template import BiomeTemplate, LayoutChoice
from aog.content.content_registry import ContentRegistry
from aog.content.element_template import ElementTemplate
from aog.content.floor_spec import FloorSpec, RareSpawn, WeightedKey
from aog.content.item_template import ItemTemplate
from aog.content.light_template import LightTemplate
from aog.content.monster_template import MonsterTemplate
from aog.content.player_class_template import PlayerClassTemplate
from aog.content.progression_rules import ProgressionRules
from aog.content.vault_template import VaultTemplate

__all__ = [
    "AppearanceTables",
    "BiomeTemplate",
    "ContentRegistry",
    "ElementTemplate",
    "FloorSpec",
    "ItemTemplate",
    "LayoutChoice",
    "LightTemplate",
    "MonsterTemplate",
    "PlayerClassTemplate",
    "PotionLook",
    "ProgressionRules",
    "RareSpawn",
    "VaultTemplate",
    "WeightedKey",
]
