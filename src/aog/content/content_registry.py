"""
Classes or Structs:
    ContentRegistry: Read-only catalogue of every template the game uses.

Purpose:
    This module is the single source of content for systems, factories and the interface.
    It replaces module-level global tables with one object passed through constructors.
    It also resolves enchanted item keys back to their base template.

Description:
    ContentRegistry is a frozen slotted dataclass built once by ContentLoader.
    Its deepcopy hook returns itself, so world snapshots share it instead of copying it.
    Helper methods look up items by full key, and tell which branch a floor belongs to.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from aog.content.appearance_tables import AppearanceTables
from aog.content.argument_script import ArgumentScript
from aog.content.biome_template import BiomeTemplate
from aog.content.champion_book import ChampionBook
from aog.content.class_path import NO_PATH, ClassPath
from aog.content.element_template import ElementTemplate
from aog.content.floor_spec import FloorSpec
from aog.content.furnishing_template import FurnishingTemplate
from aog.content.gear_catalog import GearCatalog
from aog.content.god_template import GodTemplate
from aog.content.item_template import ItemTemplate
from aog.content.monster_template import MonsterTemplate
from aog.content.places import TEMPLE, TEMPLE_BIOME, TEMPLE_NAME
from aog.content.perk_template import PerkTemplate
from aog.content.player_class_template import PlayerClassTemplate
from aog.content.progression_rules import ProgressionRules
from aog.content.race_template import RaceTemplate
from aog.content.ranked_gear_forge import RankedGearForge
from aog.content.scene_template import SceneTemplate
from aog.content.shop_book import ShopBook
from aog.content.special_spawns import SpecialTable
from aog.content.spell_template import SpellTemplate
from aog.content.theme_template import ThemeTemplate
from aog.content.trinket_forge import TrinketForge
from aog.content.trait_pairs import TraitPairs
from aog.content.vault_template import VaultTemplate
from aog.core.item_key import ItemKey
from aog.core.trinket_key import MARK

OUTSIDE = {TEMPLE: FloorSpec(TEMPLE_BIOME, 0, ())}


@dataclass(frozen=True, slots=True)
class ContentRegistry:
    classes: dict[str, PlayerClassTemplate]
    races: dict[str, RaceTemplate]
    perks: dict[str, PerkTemplate]
    monsters: dict[str, MonsterTemplate]
    items: dict[str, ItemTemplate]
    gear: GearCatalog
    trinkets: TrinketForge
    ranks: RankedGearForge
    elements: dict[str, ElementTemplate]
    biomes: tuple[BiomeTemplate, ...]
    vaults: dict[str, VaultTemplate]
    floors: tuple[FloorSpec, ...]
    specials: SpecialTable
    groups: dict[str, tuple[str, ...]]
    fixed_loot: dict[str, int]
    branch_loot: tuple[str, ...]
    consumables_per_floor: int
    appearances: AppearanceTables
    progression: ProgressionRules
    champions: ChampionBook
    shops: ShopBook
    consumable_keys: tuple[str, ...] = field(default=())
    spells: dict[str, SpellTemplate] = field(default_factory=dict)
    arguments: tuple[ArgumentScript, ...] = field(default=())
    branches: dict[str, str] = field(default_factory=dict)
    paths: dict[str, ClassPath] = field(default_factory=dict)
    scenes: dict[str, SceneTemplate] = field(default_factory=dict)
    furnishings: dict[str, FurnishingTemplate] = field(default_factory=dict)
    themes: dict[str, ThemeTemplate] = field(default_factory=dict)
    titles: dict[str, dict[str, str]] = field(default_factory=dict)
    gods: dict[str, GodTemplate] = field(default_factory=dict)
    altar_floors: tuple[int, int] = (1, 1)
    altar_count: tuple[int, int] = (0, 0)
    temple_floors: tuple[int, int] = (1, 1)
    pairs: TraitPairs = TraitPairs()

    def __deepcopy__(self, memo: dict[int, Any]) -> ContentRegistry:
        return self

    def path(self, class_key: str) -> ClassPath:
        """What the class learns on its way up; empty for a class without a path yet."""
        return self.paths.get(class_key, NO_PATH)

    def item(self, key: str) -> ItemTemplate:
        """The template for an item key, ignoring any enchantment suffix."""
        base = ItemKey.base_of(key)
        found = self.items.get(base)
        if found is not None:
            return found
        ranked = base.partition(MARK)[0] in self.items
        return (self.ranks if ranked else self.trinkets).template(base)

    def has_item(self, key: str) -> bool:
        """Whether the key names a real item, listed or rolled."""
        try:
            self.item(key)
        except (KeyError, IndexError, ValueError, StopIteration):
            return False
        return True

    def max_enchant(self, key: str) -> int:
        """How often an item can be enchanted; some materials hold more power."""
        return self.item(key).max_enchant or self.progression.max_enchant

    def biome_index(self, key: str) -> int:
        return next(i for i, biome in enumerate(self.biomes) if biome.key == key)

    def spec(self, floor: int) -> FloorSpec:
        """The plan of a floor, or of a place outside their order."""
        return OUTSIDE.get(floor) or self.floors[floor - 1]

    def look_of(self, floor: int) -> str:
        """The biome whose walls and ground a plain floor shows."""
        spec = self.spec(floor)
        return spec.look or spec.biome

    def furnishing_of(self, biome: BiomeTemplate) -> FurnishingTemplate | None:
        """The furniture of a biome, or of the one it is based on."""
        return self.furnishings.get(biome.key) or self.furnishings.get(biome.base)

    def biome_of(self, floor: int) -> BiomeTemplate:
        return self.biomes[self.biome_index(self.spec(floor).biome)]

    def boss_on(self, floor: int) -> str:
        """The boss that rules a floor, or an empty string."""
        return self.floors[floor - 1].boss if 0 < floor <= len(self.floors) else ""

    def branch_floors(self, floor: int) -> range:
        """All floors of the branch that this floor belongs to."""
        if floor in OUTSIDE:
            return range(floor, floor + 1)
        branch = self.biome_of(floor).branch
        first = last = floor
        while first > 1 and self.biome_of(first - 1).branch == branch:
            first -= 1
        while last < self.last_floor and self.biome_of(last + 1).branch == branch:
            last += 1
        return range(first, last + 1)

    def branch_name(self, floor: int) -> str:
        branch = self.biome_of(floor).branch
        return self.branches.get(branch, branch.title())

    def place_name(self, floor: int) -> str:
        """What players call a floor, such as Crypts 4."""
        if floor == TEMPLE:
            return TEMPLE_NAME
        return f"{self.branch_name(floor)} {floor - self.branch_floors(floor).start + 1}"

    @property
    def last_floor(self) -> int:
        return len(self.floors)

    def group_members(self, key: str) -> tuple[str, ...]:
        return self.groups.get(key, (key,))
