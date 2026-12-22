"""
Classes or Structs:
    CharacterContentLoader: Builds class, race and perk templates from their JSON records.

Purpose:
    This module keeps the character-building data apart from the dungeon data loader.
    Classes, races and perks share the same modifier tables, so one loader checks them all.
    A typo in a modifier name fails loudly at startup instead of doing nothing in play.

Description:
    CharacterContentLoader is a Factory that turns parsed JSON records into frozen templates.
    Every mods table is validated against MOD_KEYS and every stat against the known stats.
    It only reads data passed in, so it is safe to run inside the background content job.
"""

from __future__ import annotations

from typing import Any

from aog.content.constants import STATS
from aog.content.modifier_keys import MOD_KEYS
from aog.content.perk_template import PerkTemplate
from aog.content.player_class_template import PlayerClassTemplate
from aog.content.race_template import RaceTemplate


class CharacterContentLoader:
    def classes(self, records: list[dict[str, Any]]) -> dict[str, PlayerClassTemplate]:
        return {
            r["key"]: PlayerClassTemplate(
                key=r["key"],
                name=r["name"],
                blurb=r["blurb"],
                stats=self._stats(r["key"], r["stats"]),
                gear=dict(r["gear"]),
                tunic=tuple(r["tunic"]),
                level_stats=tuple(r["level_stats"]),
                abilities=tuple(r.get("abilities", ())),
                mods=self._mods(r["key"], r.get("mods", {})),
                bag=tuple(r.get("bag", ())),
                pros=tuple(r.get("pros", ())),
                cons=tuple(r.get("cons", ())),
                spells=tuple(r.get("spells", ())),
            )
            for r in records
        }

    def races(self, records: list[dict[str, Any]]) -> dict[str, RaceTemplate]:
        return {
            r["key"]: RaceTemplate(
                key=r["key"],
                name=r["name"],
                blurb=r["blurb"],
                stats=self._stats(r["key"], r.get("stats", {})),
                mods=self._mods(r["key"], r.get("mods", {})),
                ability=r["ability"],
                skin=tuple(r["skin"]),
                pros=tuple(r.get("pros", ())),
                cons=tuple(r.get("cons", ())),
            )
            for r in records
        }

    def perks(self, records: list[dict[str, Any]]) -> dict[str, PerkTemplate]:
        return {
            r["key"]: PerkTemplate(
                key=r["key"],
                name=r["name"],
                desc=r["desc"],
                tags=tuple(r.get("tags", ())),
                requires=tuple(r.get("requires", ())),
                stats=self._stats(r["key"], r.get("stats", {})),
                mods=self._mods(r["key"], r.get("mods", {})),
                mutation=bool(r.get("mutation", False)),
            )
            for r in records
        }

    @staticmethod
    def _mods(owner: str, mods: dict[str, int]) -> dict[str, int]:
        unknown = set(mods) - MOD_KEYS
        if unknown:
            raise ValueError(f"{owner}: unknown modifiers {sorted(unknown)}")
        return {key: int(value) for key, value in mods.items()}

    @staticmethod
    def _stats(owner: str, stats: dict[str, int]) -> dict[str, int]:
        unknown = set(stats) - set(STATS)
        if unknown:
            raise ValueError(f"{owner}: unknown stats {sorted(unknown)}")
        return {key: int(value) for key, value in stats.items()}
