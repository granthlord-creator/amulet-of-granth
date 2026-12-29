"""
Classes or Structs:
    TrinketLoader: Builds the TrinketCatalog from the parsed trinkets json.

Purpose:
    This module keeps the JSON details of small gear out of the main content loader.
    A spelling mistake in a stat or a modifier should stop the game at once.
    The rest of the game only ever sees typed and frozen tables.

Description:
    TrinketLoader is a stateless Factory with one entry point.
    It checks every modifier name against the known modifier keys.
    Lists become tuples, so the catalog can be shared between threads.
"""

from __future__ import annotations

from typing import Any

from aog.content.constants import LEVEL_UP_STATS, RESIST_NAMES
from aog.content.modifier_keys import MOD_KEYS
from aog.content.trinket_catalog import (
    AwakenedRolls,
    LegendaryRolls,
    Span,
    TrinketCatalog,
    TrinketKind,
    TrinketMaterial,
    TrinketTrait,
)


class TrinketLoader:
    @classmethod
    def catalog(cls, data: dict[str, Any]) -> TrinketCatalog:
        extras = {name: tuple(sizes) for name, sizes in data["extras"].items()}
        kinds = [TrinketKind(**r) for r in data["kinds"]]
        materials = [
            TrinketMaterial(**{**r, "kinds": tuple(r["kinds"]), "color": tuple(r["color"])})
            for r in data["materials"]
        ]
        traits = [TrinketTrait(**r) for r in data["traits"]]
        unknown = {s for k in kinds for s in k.stats} - {*LEVEL_UP_STATS, *extras}
        unknown |= {key for trait in traits for key in trait.mods} - MOD_KEYS
        unknown |= {m.element for m in materials} - RESIST_NAMES.keys()
        unknown |= {k for m in materials for k in m.kinds} - {k.kind for k in kinds}
        if unknown:
            raise ValueError(f"unknown names in trinkets: {sorted(unknown)}")
        best = data["legendary"]
        return TrinketCatalog(
            kinds={kind.kind: kind for kind in kinds},
            traits={trait.key: trait for trait in traits},
            materials={material.key: material for material in materials},
            material_resistance=tuple(data["material_resistance"]),
            rank_odds=data["rank_odds"],
            champion_odds=data["champion_odds"],
            attribute=cls._spans(data["attribute"]),
            extras=extras,
            resistance=tuple(data["resistance"]),
            awakened=AwakenedRolls(**data["awakened"]),
            legendary=LegendaryRolls(
                cls._spans(best["attribute"]),
                cls._spans(best["resistance"]),
                tuple(best["rolls"]),
                best["resistance_share"],
                best["flawed_pct"],
            ),
            favoured=data["favoured"],
            opposed_pct=data["opposed_pct"],
        )

    @staticmethod
    def _spans(rows: list[list[int]]) -> tuple[Span, ...]:
        return tuple((low, high) for low, high in rows)
