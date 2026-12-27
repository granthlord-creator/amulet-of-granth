"""
Classes or Structs:
    RankedGearForge: Turns the key of a Magic, Awakened or Legendary piece into a template.

Purpose:
    This module adds a rank on top of ordinary forged gear.
    A ranked helmet keeps every number of the plain one and only gains something.
    Each one is made the first time somebody asks for it, because there are far too many.

Description:
    RankedGearForge is a Factory with a Flyweight cache that decorates existing templates.
    It reads the same TrinketKey text as small gear, with the plain item's key in front.
    Elements stay outside, because ItemKey has carried them for enchanted weapons all along.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import replace
from typing import Any

from aog.content.constants import RESIST_NAMES, STATS
from aog.content.gear_rank_catalog import GearRankCatalog
from aog.content.item_template import ItemTemplate
from aog.content.trinket_forge import FIELDS
from aog.core.trinket_key import AWAKENED, MAGIC, TrinketKey


class RankedGearForge:
    def __init__(self, catalog: GearRankCatalog, items: Mapping[str, ItemTemplate]) -> None:
        self.catalog = catalog
        self._items = items
        self._made: dict[str, ItemTemplate] = {}

    def template(self, key: str) -> ItemTemplate:
        found = self._made.get(key)
        if found is None:
            found = self._made[key] = self._make(key)
        return found

    def _make(self, key: str) -> ItemTemplate:
        roll = TrinketKey.parse(key)
        plain = self._items[roll.kind]
        changes: dict[str, Any] = {"key": key, "rank": roll.rank}
        if roll.rank == AWAKENED:
            return replace(plain, **changes, **self._awaken(plain, roll.word))
        stats, resists = dict(plain.stats), dict(plain.resists)
        for name, value in roll.rolls:
            if name in STATS:
                stats[name] = stats.get(name, 0) + value
            elif name in RESIST_NAMES:
                resists[name] = resists.get(name, 0) + value
            else:
                field = FIELDS.get(name, name)
                changes[field] = getattr(plain, field) + value
        suffix = roll.word
        if roll.rank == MAGIC:
            suffix = f"{RESIST_NAMES[roll.rolls[0][0]]} Resistance"
        name = f"{plain.name} of {suffix}"
        return replace(plain, name=name, stats=stats, resists=resists, **changes)

    def _awaken(self, plain: ItemTemplate, word: str) -> dict[str, Any]:
        trait = self.catalog.traits[word]
        changes: dict[str, Any] = {
            "name": f"{trait.name} {plain.name}",
            "mods": {**plain.mods, **trait.mods},
            "trait": trait.text,
        }
        if trait.light:
            stats = {stat: value for stat, value in plain.stats.items() if stat != "spd"}
            changes |= {"noise": plain.noise // 2, "burden": plain.burden // 2, "stats": stats}
        return changes
