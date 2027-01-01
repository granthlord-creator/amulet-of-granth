"""
Classes or Structs:
    PowerMuddle: Mixes up the buttons of a hero who annoyed Ozmund.

Purpose:
    This module lets two abilities trade places, and takes one away for a floor.
    Both are punishments of the god who forgets things.
    The rest of the game only ever sees the finished list.

Description:
    PowerMuddle changes the list of ability keys that ModifierSystem hands out.
    What is swapped or forgotten stands in the FaithComponent.
    The swap lasts only as long as its buff.
"""

from __future__ import annotations

from aog.ecs.entity import Entity
from aog.systems.faith.constants import MIXED_UP


class PowerMuddle:
    @staticmethod
    def apply(hero: Entity, keys: tuple[str, ...]) -> tuple[str, ...]:
        faith = hero.faith
        if faith is None:
            return keys
        if MIXED_UP in hero.status.buffs:
            one, other = faith.swapped
            trade = {one: other, other: one}
            keys = tuple(trade.get(key, key) for key in keys)
        return tuple(key for key in keys if key != faith.forgotten)
