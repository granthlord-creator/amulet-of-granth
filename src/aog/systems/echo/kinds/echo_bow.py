"""
Classes or Structs:
    EchoBow: Puts a bow and arrows into the hands of a Ranger's Echo.

Purpose:
    This module makes sure that the Echo can shoot even while the Ranger holds a dagger.
    Rangers often change weapons when an enemy gets close, which is also when they rewind.
    The volley is free, so an empty quiver must not stop it either.

Description:
    EchoBow is stateless and changes only the gear of the Echo's body, which is a copy.
    It looks at the hands first, then at the second weapon set and at last in the pack.
    Without fitting ammunition the Echo gets plain arrows or bolts.
"""

from __future__ import annotations

from collections.abc import Iterator

from aog.content.content_registry import ContentRegistry
from aog.ecs.entity import Entity
from aog.systems.ranged.ranged_loadout import RangedLoadout

PLAIN_AMMO = {"bow": "arrows", "crossbow": "bolts"}


class EchoBow:
    @classmethod
    def string(cls, body: Entity, content: ContentRegistry) -> None:
        gear = body.equipment
        if gear is None or RangedLoadout.of(body, content).ready:
            return
        held = RangedLoadout.of(body, content).launcher_key
        owned = (key for key in cls._owned(body) if content.item(key).is_launcher)
        launcher = held or next(owned, None)
        if launcher is None:
            return
        if held is None:
            gear.slots.pop("hand2", None)
            gear.slots["hand1"] = launcher
        kind = content.item(launcher).launcher
        fitting = (
            key
            for key in cls._owned(body)
            if content.item(key).kind == "ammo" and content.item(key).launcher == kind
        )
        gear.slots["ammo"] = next(fitting, PLAIN_AMMO[kind])

    @staticmethod
    def _owned(body: Entity) -> Iterator[str]:
        if body.equipment is not None:
            yield from body.equipment.slots.values()
            yield from body.equipment.spare.values()
        if body.inventory is not None:
            yield from (key for key in body.inventory.cells if key)
