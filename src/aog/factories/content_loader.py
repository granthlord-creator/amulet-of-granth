"""
Classes or Structs:
    ContentLoader: Reads the JSON data files and builds the ContentRegistry.

Purpose:
    This module turns the human-edited JSON files into typed, immutable templates.
    It is the only code that knows the layout of the data folder, including extra item files.
    Doing the parsing once at startup keeps the rest of the game free of JSON handling.

Description:
    ContentLoader is a Factory that reads each file with pathlib and the json module.
    Lists become tuples, and class, race, perk and spell records go through their own loaders.
    The loader does pure file reading, so it is safe to run inside a background job.
"""

from __future__ import annotations

import json
import logging
from pathlib import Path
from typing import Any

from aog.content.appearance_tables import AppearanceTables, PotionLook
from aog.content.argument_script import ArgumentScript
from aog.content.biome_template import BiomeTemplate, LayoutChoice
from aog.content.content_registry import ContentRegistry
from aog.content.element_template import ElementTemplate
from aog.content.floor_spec import FloorSpec, WeightedKey
from aog.content.item_template import ItemTemplate
from aog.content.light_template import LightTemplate
from aog.content.monster_template import MonsterTemplate
from aog.content.progression_rules import ProgressionRules
from aog.content.ranked_gear_forge import RankedGearForge
from aog.content.special_spawns import SpecialSpawn, SpecialTable
from aog.content.trinket_forge import TrinketForge
from aog.content.trait_pairs import TraitPairs
from aog.content.vault_template import VaultTemplate
from aog.factories.champion_content_loader import ChampionContentLoader
from aog.factories.character_content_loader import CharacterContentLoader
from aog.factories.class_path_loader import ClassPathLoader
from aog.factories.gear_forge import GearForge
from aog.factories.gear_rank_loader import GearRankLoader
from aog.factories.god_content_loader import GodContentLoader
from aog.factories.scene_content_loader import SceneContentLoader
from aog.factories.shop_content_loader import ShopContentLoader
from aog.factories.spell_content_loader import SpellContentLoader
from aog.factories.theme_content_loader import ThemeContentLoader
from aog.factories.trinket_loader import TrinketLoader

logger = logging.getLogger(__name__)

DEFAULT_DATA_DIR = Path(__file__).resolve().parent.parent / "data"
COLOR_FIELDS = ("color", "blood", "tunic", "floor", "wall", "accent")


def _with_colors(record: dict[str, Any]) -> dict[str, Any]:
    out = dict(record)
    for name in COLOR_FIELDS:
        if name in out and isinstance(out[name], list):
            out[name] = tuple(out[name])
    return out


def _with_tags(record: dict[str, Any]) -> dict[str, Any]:
    out = dict(record)
    for name in ("tags", "spells", "behaviours", "pastimes"):
        if name in out:
            out[name] = tuple(out[name])
    return out


class ContentLoader:
    """Builds a ContentRegistry from the JSON files in a data folder."""

    def __init__(self, data_dir: Path = DEFAULT_DATA_DIR) -> None:
        self._data_dir = data_dir

    def _read(self, name: str) -> Any:
        return json.loads((self._data_dir / name).read_text(encoding="utf-8"))

    def load(self) -> ContentRegistry:
        logger.info("loading content from %s", self._data_dir)
        forged, gear = GearForge(self._read("gear.json")).forge()
        items = forged | {
            r["key"]: ItemTemplate(**_with_colors(r)) for r in self._item_records()
        }
        floors_data, gods = self._read("floors.json"), self._read("gods.json")
        characters = CharacterContentLoader()
        ranks = GearRankLoader.catalog(self._read("gear_ranks.json"))
        trinkets = TrinketLoader.catalog(self._read("trinkets.json"))
        scenes = self._read("scenes.json")
        arguments = tuple(
            ArgumentScript(tuple(r["lines"]), tuple(r["kinds"]))
            for r in self._read("arguments.json")
        )
        registry = ContentRegistry(
            classes=characters.classes(self._read("classes.json")),
            races=characters.races(self._read("races.json")),
            titles=self._read("titles.json"),
            perks=characters.perks(self._read("perks.json")),
            monsters={
                r["key"]: MonsterTemplate(**_with_tags(_with_colors(r)))
                for r in self._read("monsters.json")
            },
            items=items,
            gear=gear,
            ranks=RankedGearForge(ranks, items),
            trinkets=TrinketForge(trinkets),
            elements={
                r["key"]: ElementTemplate(**_with_colors(r))
                for r in self._read("elements.json")
            },
            biomes=self._load_biomes(self._read("biomes.json")),
            vaults={
                r["key"]: VaultTemplate(
                    r["key"],
                    tuple(r["rows"]),
                    r.get("min_floor", 1),
                    tuple(r.get("guests", ())),
                    r.get("upright", False),
                    r.get("unique", False),
                )
                for r in self._read("vaults.json")
            },
            floors=tuple(self._load_floor(r) for r in floors_data["floors"]),
            specials=self._load_specials(floors_data["specials"]),
            groups={k: tuple(v) for k, v in floors_data["groups"].items()},
            fixed_loot=dict(floors_data["fixed_loot"]),
            branch_loot=tuple(floors_data["branch_loot"]),
            consumables_per_floor=floors_data["consumables_per_floor"],
            appearances=self._load_appearances(),
            progression=ProgressionRules(**self._read("progression.json")).with_xp_table(),
            champions=ChampionContentLoader.book(self._read("champions.json")),
            shops=ShopContentLoader.book(self._read("shops.json")),
            consumable_keys=tuple(k for k, it in items.items() if it.consumable),
            spells=SpellContentLoader().spells(self._read("spells.json")),
            arguments=arguments + SceneContentLoader.scripts(scenes),
            scenes=SceneContentLoader.scenes(scenes, len(arguments)),
            furnishings=SceneContentLoader.furnishings(self._read("furnishings.json")),
            branches=dict(floors_data["branches"]),
            themes=ThemeContentLoader.themes(self._read("themes.json")),
            paths=ClassPathLoader.paths(self._read("class_paths.json")),
            gods=GodContentLoader.gods(gods, items),
            altar_floors=tuple(gods["altar_floors"]),
            altar_count=tuple(gods["altar_count"]),
            temple_floors=tuple(gods["temple_floors"]),
            pairs=TraitPairs.build(
                self._read("trait_pairs.json"), {*ranks.traits, *trinkets.traits}
            ),
        )
        return registry

    def _item_records(self) -> list[dict[str, Any]]:
        """Records from items.json followed by every items_*.json file in name order."""
        records: list[dict[str, Any]] = list(self._read("items.json"))
        for path in sorted(self._data_dir.glob("items_*.json")):
            records += self._read(path.name)
        return records

    @classmethod
    def _load_biomes(cls, records: list[dict[str, Any]]) -> tuple[BiomeTemplate, ...]:
        """Every biome; one with a base starts as a copy of it and changes only what it names."""
        full: dict[str, dict[str, Any]] = {}
        for record in records:
            full[record["key"]] = {**full.get(record.get("base", ""), {}), **record}
        return tuple(cls._load_biome(record) for record in full.values())

    @staticmethod
    def _load_biome(record: dict[str, Any]) -> BiomeTemplate:
        r = _with_colors(record)
        if "layouts" in r:
            r["layouts"] = tuple(LayoutChoice(**c) for c in r["layouts"])
        for name in ("vaults", "decor", "vault_count", "regions", "coffins"):
            if name in r:
                r[name] = tuple(r[name])
        light = {k: tuple(v) if isinstance(v, list) else v for k, v in r.get("light", {}).items()}
        r["light"] = LightTemplate(**light)
        return BiomeTemplate(**r)

    @staticmethod
    def _load_floor(record: dict[str, Any]) -> FloorSpec:
        return FloorSpec(
            record["biome"],
            record["size"],
            tuple(WeightedKey(m["key"], m["weight"]) for m in record["monsters"]),
            tuple(record["gear"]),
            record.get("layout", ""),
            record.get("boss", ""),
            tuple(record["spells"]),
            record.get("look", ""),
        )

    @staticmethod
    def _load_specials(record: dict[str, Any]) -> SpecialTable:
        spawns = tuple(SpecialSpawn(**s) for s in record["spawns"])
        return SpecialTable(**{**record, "spawns": spawns})

    def _load_appearances(self) -> AppearanceTables:
        r = self._read("appearances.json")
        return AppearanceTables(
            tuple(r["scroll_syllables"]),
            tuple(PotionLook(p["name"], tuple(p["color"])) for p in r["potion_looks"]),
            tuple(tuple(c) for c in r["seal_colors"]),
        )
