"""
Classes or Structs:
    GearForge: Builds an item template for every base in every material.

Purpose:
    This module turns the short gear data into ready items.
    It keeps 29 bases in up to eight materials from being written out by hand.
    Everything after loading treats forged gear like any other item.

Description:
    GearForge is a Factory that runs once while the content loads.
    Keys join material and base, such as steel_sword, so they read well in saves and tests.
    Materials can speed up weapons, muffle heavy pieces and allow more enchantments.
"""

from __future__ import annotations

from typing import Any

from aog.content.gear_catalog import GearBase, GearCatalog, GearMaterial
from aog.content.item_template import ItemTemplate
from aog.systems.constants import HEAVY_STEALTH_PENALTY


# No material makes a bow or crossbow quicker than a plain blow.
FASTEST_SHOT = 100


class GearForge:
    def __init__(self, data: dict[str, Any]) -> None:
        self._materials = [
            GearMaterial(**{**r, "families": tuple(r["families"]), "color": tuple(r["color"])})
            for r in data["materials"]
        ]
        self._bases = tuple(
            GearBase(**{**r, "tiers": {k: tuple(v) for k, v in r["tiers"].items()}})
            for r in data["bases"]
        )

    def forge(self) -> tuple[dict[str, ItemTemplate], GearCatalog]:
        """Every forged item by key, and the catalog loot is drawn from."""
        items: dict[str, ItemTemplate] = {}
        keys: dict[tuple[str, int], tuple[str, ...]] = {}
        for base in self._bases:
            for material in self._materials:
                if base.family in material.families:
                    item = self._make(base, material)
                    items[item.key] = item
                    slot = (base.key, material.tier)
                    keys[slot] = (*keys.get(slot, ()), item.key)
        return items, GearCatalog(self._bases, keys)

    @staticmethod
    def _make(base: GearBase, material: GearMaterial) -> ItemTemplate:
        numbers = {name: values[material.tier - 1] for name, values in base.tiers.items()}
        fixed = dict(base.fixed)
        if base.kind == "weapon":
            swing = round(fixed["attack_time"] * material.swing_pct / 100)
            fixed["attack_time"] = max(FASTEST_SHOT, swing) if "launcher" in fixed else swing
        for table in ("mods", "habit", "honed"):
            fixed[table] = dict(fixed.get(table, {}))
        loud = fixed.pop("noisy", False) or fixed.get("heavy", False)
        noise = HEAVY_STEALTH_PENALTY * material.noise_pct // 100 if loud else 0
        return ItemTemplate(
            key=f"{material.key}_{base.key}",
            name=f"{material.name} {base.name}",
            kind=base.kind,
            style=base.style,
            color=material.color,
            weight=base.weight,
            base=base.key,
            tier=material.tier,
            family=base.family,
            max_enchant=material.max_enchant,
            noise=noise,
            **numbers,
            **fixed,
        )
