"""
Classes or Structs:
    TrinketForge: Turns the key of a rolled ring, amulet, cape or belt into an item template.

Purpose:
    This module lets rolled items behave like any other item in the rules and on screen.
    Their number is far too large to build them all in advance.
    Each one is therefore made the first time somebody asks for it.

Description:
    TrinketForge is a Factory with a Flyweight cache, so equal keys share one template.
    The gem or hide is part of the kind, and keys from older saves may lack it.
    Unknown keys raise a KeyError, just like a missing entry of the item table.
"""

from __future__ import annotations

from typing import Any

from aog.content.constants import RESIST_NAMES, STATS
from aog.content.item_template import ItemTemplate
from aog.content.trinket_catalog import TrinketCatalog, TrinketMaterial
from aog.core.trinket_key import AWAKENED, LEGENDARY, MAGIC, PLAIN, TrinketKey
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
        gem, _, plain_kind = roll.kind.rpartition("_")
        kind = self.catalog.kinds[plain_kind]
        material = self.catalog.materials[gem] if gem else None
        if material is not None and kind.kind not in material.kinds:
            raise KeyError(key)
        if material is None and roll.rank == PLAIN:
            raise KeyError(key)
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
            name=self._name(roll, f"{material.name} {kind.name}" if material else kind.name),
            kind=kind.kind,
            style=kind.style,
            color=material.color if material else self._old_color(roll.rank, resists),
            stats=stats,
            resists=self._protected(material, roll.tier, resists),
            tier=roll.tier,
            rank="" if roll.rank == PLAIN else roll.rank,
            **fields,
        )

    @staticmethod
    def _old_color(rank: str, resists: dict[str, int]) -> Color:
        """The colour of a piece from before there were gems and hides."""
        return RANK_COLORS.get(rank) or RESIST_COLORS[next(iter(resists))]

    def _protected(
        self, material: TrinketMaterial | None, tier: int, resists: dict[str, int]
    ) -> dict[str, int]:
        """The rolled resistances and that of the material."""
        if material is None:
            return resists
        own = {material.element: self.catalog.material_resistance[tier - 1]}
        total = {name: own.get(name, 0) + resists.get(name, 0) for name in (*own, *resists)}
        return {name: value for name, value in total.items() if value}

    def _name(self, roll: TrinketKey, base: str) -> str:
        if roll.rank == PLAIN:
            return base
        if roll.rank == MAGIC:
            element = roll.rolls[0][0]
            if any(value < 0 for name, value in roll.rolls if name in RESIST_NAMES):
                return f"{base} of {OPPOSED_NAMES[element]}"
            return f"{base} of {RESIST_NAMES[element]} Resistance"
        if roll.rank == AWAKENED:
            return f"{self.catalog.traits[roll.word].name} {base}"
        return f"{base} of {roll.word}"
