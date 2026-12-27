"""
Classes or Structs:
    ManaRefiller: Fills a character's mana pool if one exists, found by duck typing.

Purpose:
    This module lets the debug arena refill mana without depending on the mana component.
    The mana component arrives with the spell schools, possibly after the arena itself.
    Characters without mana are left alone and the refill simply reports that it did nothing.

Description:
    ManaRefiller is a stateless helper that looks for a mana attribute on the entity.
    The maximum comes from a max_mana method on the stats system or a maximum field on the pool.
    Common field names are tried in order, so the first matching pair is filled.
"""

from __future__ import annotations

from typing import Any

from aog.ecs.entity import Entity

FIELD_PAIRS: tuple[tuple[str, str], ...] = (
    ("mp", "max_mp"),
    ("mana", "max_mana"),
    ("current", "maximum"),
    ("value", "max_value"),
    ("current", "max"),
)


class ManaRefiller:
    @staticmethod
    def refill(entity: Entity, stats: Any) -> bool:
        """Fill the entity's mana to its maximum; False when there is no usable mana pool."""
        pool = getattr(entity, "mana", None)
        if pool is None or isinstance(pool, (int, float)):
            return False
        derived = getattr(stats, "max_mana", None)
        for current, maximum in FIELD_PAIRS:
            if not hasattr(pool, current):
                continue
            value = derived(entity) if callable(derived) else getattr(pool, maximum, None)
            if isinstance(value, int):
                setattr(pool, current, value)
                return True
        return False
