"""
Classes or Structs:
    TrinketForge: Turns the key of a rolled ring, amulet, cape or belt into an item template.

Purpose:
    This module lets rolled items behave like any other item in the rules and on screen.
    Their number is far too large to build them all in advance.
    Each one is therefore made the first time somebody asks for it.

Description:
    TrinketForge is a Factory with a Flyweight cache, so equal keys share one template.
    The template depends on nothing but the key and the catalog, which keeps replays exact.
    Unknown keys raise a KeyError, just like a missing entry of the item table.
"""

from __future__ import annotations

from typing import Any

from aog.content.constants import RESIST_NAMES, STATS
from aog.content.item_template import ItemTemplate
from aog.content.trinket_catalog import TrinketCatalog
from aog.core.trinket_key import AWAKENED, LEGENDARY, MAGIC, TrinketKey
from aog.core.types import Color

FIELDS: dict[str, str] = {"health": "max_hp"}
RESIST_COLORS: dict[str, Color] = {
    "fire": (232, 104, 52),
    "frost": (112, 184, 244),
    "storm": (232, 216, 104),
    "venom": (112, 200, 84),
}
OPPOSED_NAMES = {"fire": "Embers", "frost": "Winter", "venom": "Vipers", "storm": "Storms"}
RANK_COLORS: dict[str, Color] = {AWAKENED: (168, 104, 224), LEGENDARY: (244, 196, 72)}


class TrinketForge:
    def __init__(self, catalog: TrinketCatalog) -> None:
        self.catalog = catalog
        self._made: dict[str, ItemTemplate] = {}

    def template(self, key: str) -> ItemTemplate:
        found = self._made.get(key)
        if found is None:
            found = self._made[key] = self._make(key)
        return found

    def _make(self, key: str) -> ItemTemplate:
        roll = TrinketKey.parse(key)
        kind = self.catalog.kinds[roll.kind]
        stats: dict[str, int] = {}
        resists: dict[str, int] = {}
        fields: dict[str, Any] = {}
        for name, value in roll.rolls:
            if name in STATS:
                stats[name] = value
            elif name in RESIST_NAMES:
                resists[name] = value
            else:
                fields[FIELDS.get(name, name)] = value
        if roll.rank == AWAKENED:
            trait = self.catalog.traits[roll.word]
            fields |= {
                "mods": dict(trait.mods),
                "trait": trait.text,
                "difficult": trait.difficult,
                "price": trait.price,
            }
        return ItemTemplate(
            key=key,
            name=self._name(roll, kind.name, resists),
            kind=kind.kind,
            style=kind.style,
            color=RANK_COLORS.get(roll.rank) or RESIST_COLORS[next(iter(resists))],
            stats=stats,
            resists=resists,
            tier=roll.tier,
            rank=roll.rank,
            **fields,
        )

    def _name(self, roll: TrinketKey, base: str, resists: dict[str, int]) -> str:
        if roll.rank == MAGIC and min(resists.values()) < 0:
            return f"{base} of {OPPOSED_NAMES[next(iter(resists))]}"
        if roll.rank == MAGIC:
            return f"{base} of {RESIST_NAMES[next(iter(resists))]} Resistance"
        if roll.rank == AWAKENED:
            return f"{self.catalog.traits[roll.word].name} {base}"
        return f"{base} of {roll.word}"
