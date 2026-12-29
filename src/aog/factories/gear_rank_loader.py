"""
Classes or Structs:
    GearRankLoader: Builds the GearRankCatalog from the parsed gear_ranks json.

Purpose:
    This module keeps the JSON details of ranked gear out of the main content loader.
    A spelling mistake in a modifier should stop the game at once.
    The rest of the game only ever sees typed and frozen tables.

Description:
    GearRankLoader is a stateless Factory with one entry point.
    It checks every modifier name against the known modifier keys.
    Lists become tuples, so the catalog can be shared between threads.
"""

from __future__ import annotations

from typing import Any

from aog.content.gear_rank_catalog import GearRankCatalog, GearTrait
from aog.content.modifier_keys import MOD_KEYS


class GearRankLoader:
    @staticmethod
    def catalog(data: dict[str, Any]) -> GearRankCatalog:
        lists = ("on", "bases", "not_on", "likes")
        traits = [
            GearTrait(**{**record, **{name: tuple(record.get(name, ())) for name in lists}})
            for record in data["traits"]
        ]
        unknown = {key for trait in traits for key in (*trait.mods, *trait.habit)} - MOD_KEYS
        if unknown:
            raise ValueError(f"unknown modifiers in gear ranks: {sorted(unknown)}")
        weights = {
            base: record["weights"] for record in data["stat_weights"] for base in record["bases"]
        }
        known = {stat for stats in data["legendary_stats"].values() for stat in stats}
        misspelt = {stat for table in weights.values() for stat in table} - known
        if misspelt:
            raise ValueError(f"unknown stats in gear ranks: {sorted(misspelt)}")
        return GearRankCatalog(
            rank_odds=data["rank_odds"],
            champion_magic=data["champion_magic"],
            legendary_stats={side: tuple(s) for side, s in data["legendary_stats"].items()},
            traits={trait.key: trait for trait in traits},
            stat_weights=weights,
        )
