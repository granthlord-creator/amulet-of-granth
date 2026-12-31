"""
Classes or Structs:
    FoeWatch: Tells who is after the hero and how much a crowd is worth.

Purpose:
    This module gives every god the same answer to who is in a fight.
    Fleeing, crowds and the end of a fight all depend on it.
    Sleeping and frightened enemies never count.

Description:
    FoeWatch is a stateless helper that only reads the world.
    An enemy is after the hero when it has noticed them, is in sight and isn't afraid.
    The Showman passive turns the size of the crowd into bonus damage.
"""

from __future__ import annotations

from aog.content import modifier_keys as mk
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.systems.faith.constants import SHOWMAN_MAX_PCT
from aog.systems.traits.modifiers import Modifiers


class FoeWatch:
    @staticmethod
    def after(world: World) -> list[Entity]:
        """Every enemy in sight that has noticed the hero and wants to fight."""
        return [
            m
            for m in world.monsters()
            if m.awareness.aware and world.spotted(m) and "fear" not in m.status.buffs
        ]

    @classmethod
    def showman_pct(cls, world: World, mods: Modifiers) -> int:
        """Extra damage in percent for a follower who loves a crowd."""
        each = mods.get(mk.SHOWMAN)
        return min(SHOWMAN_MAX_PCT, each * len(cls.after(world))) if each else 0

    @staticmethod
    def counts(monster: Entity) -> bool:
        """Raised and summoned creatures never matter to a god, or they could be farmed."""
        body = monster.monster
        return body is not None and not body.raised and not body.summoned
