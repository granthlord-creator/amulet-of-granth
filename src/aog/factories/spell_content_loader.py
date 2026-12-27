"""
Classes or Structs:
    SpellContentLoader: Builds spell templates from the records of spells json.

Purpose:
    This module keeps the spell data format in one place, apart from the dungeon data loader.
    Spells nest their effect steps, so they need a small recursive parser of their own.
    A typo in a school, delivery or shape fails loudly at startup instead of doing nothing in play.

Description:
    SpellContentLoader is a Factory that turns parsed JSON records into frozen SpellTemplate values.
    Effect steps become SpellEffectSpec values, and nested effects lists are parsed recursively.
    It only reads data passed in, so it is safe to run inside the background content job.
"""

from __future__ import annotations

from typing import Any

from aog.content.spell_effect_spec import SpellEffectSpec
from aog.content.spell_template import SpellTemplate

SCHOOLS: tuple[str, ...] = ("blood", "poison", "earth", "fire", "lightning", "frost", "wind")
DELIVERIES = frozenset({"instant", "projectile"})
SHAPES = frozenset({"single", "area", "self", "self_area", "tile", "line"})
EFFECT_LISTS = ("effects", "ground", "self_effects")


class SpellContentLoader:
    def spells(self, records: list[dict[str, Any]]) -> dict[str, SpellTemplate]:
        out: dict[str, SpellTemplate] = {}
        for record in records:
            template = self._spell(record)
            if template.key in out:
                raise ValueError(f"spell {template.key!r} defined twice")
            out[template.key] = template
        return out

    def _spell(self, record: dict[str, Any]) -> SpellTemplate:
        r = dict(record)
        key = r["key"]
        r["schools"] = tuple(r["schools"])
        r["color"] = tuple(r["color"])
        unknown = set(r["schools"]) - set(SCHOOLS)
        if unknown or r["delivery"] not in DELIVERIES or r["shape"] not in SHAPES:
            raise ValueError(f"spell {key}: bad schools, delivery or shape")
        for name in EFFECT_LISTS:
            r[name] = tuple(self._effect(e) for e in r.get(name, ()))
        return SpellTemplate(**r)

    def _effect(self, record: dict[str, Any]) -> SpellEffectSpec:
        params = {k: v for k, v in record.items() if k not in ("type", "effects")}
        nested = tuple(self._effect(e) for e in record.get("effects", ()))
        return SpellEffectSpec(record["type"], params, nested)
