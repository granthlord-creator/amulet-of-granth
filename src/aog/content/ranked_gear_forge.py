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
from aog.content.modifier_keys import FUSSY_SCHOOLS
from aog.content.trinket_forge import FIELDS
from aog.core.trinket_key import AWAKENED, MAGIC, TrinketKey

FUSSY, FUSSY_PCT = "fussy", 25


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
        named = {"key": key, "rank": roll.rank}
        if roll.rank == AWAKENED:
            woken = self._awaken(plain, roll) if roll.word else {}
            rolls = roll.rolls[1:] if roll.word == FUSSY else roll.rolls
            return self._with_rolls(replace(plain, **named, **woken), rolls)
        suffix = roll.word
        if roll.rank == MAGIC:
            suffix = f"{RESIST_NAMES[roll.rolls[0][0]]} Resistance"
        named["name"] = f"{plain.name} of {suffix}"
        return self._with_rolls(replace(plain, **named), roll.rolls)

    @staticmethod
    def _with_rolls(plain: ItemTemplate, rolls: tuple[tuple[str, int], ...]) -> ItemTemplate:
        """The piece with every random stat added to what it has already."""
        changes: dict[str, Any] = {}
        stats, resists = dict(plain.stats), dict(plain.resists)
        for name, value in rolls:
            if name in STATS:
                stats[name] = stats.get(name, 0) + value
            elif name in RESIST_NAMES:
                resists[name] = resists.get(name, 0) + value
            else:
                field = FIELDS.get(name, name)
                changes[field] = getattr(plain, field) + value
        return replace(plain, stats=stats, resists=resists, **changes)

    def _awaken(self, plain: ItemTemplate, roll: TrinketKey) -> dict[str, Any]:
        trait = self.catalog.traits[roll.word]
        changes: dict[str, Any] = {
            "name": f"{trait.name} {plain.name}",
            "mods": {**plain.mods, **trait.mods},
            "habit": self._better(plain.habit, trait.habit),
            "honed": self._better(plain.honed, trait.habit) if plain.honed else {},
            "trait": trait.text,
            "difficult": trait.difficult,
            "price": trait.price,
        }
        if set(plain.habit) & set(trait.habit):
            changes |= {"habit_text": "", "honed_text": ""}
        if trait.key == FUSSY:
            school = roll.rolls[0][0] if roll.rolls else FUSSY_SCHOOLS[0]
            changes["mods"] = {**plain.mods, f"{FUSSY}_{school}": FUSSY_PCT}
            changes["trait"] = trait.text.format(school=school.capitalize())
        for name, value in trait.changes.items():
            if name == "defense_pct":
                changes["defense"] = round(plain.defense * (100 + value) / 100)
            else:
                changes["stats"] = {**plain.stats, name: plain.stats.get(name, 0) + value}
        if trait.light:
            stats = {stat: value for stat, value in plain.stats.items() if stat != "spd"}
            changes |= {"noise": plain.noise // 2, "burden": plain.burden // 2, "stats": stats}
        return changes

    @staticmethod
    def _better(habit: Mapping[str, int], change: Mapping[str, int]) -> dict[str, int]:
        """The habit with whatever the trait does better."""
        return {
            key: max(habit.get(key, 0), change.get(key, 0)) for key in (*habit, *change)
        }
