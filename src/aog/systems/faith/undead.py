"""
Classes or Structs:
    Undead: Tells who is dead already.

Purpose:
    This module answers one question for everything that has to do with Aldren.
    His passive, his relic, his last gift and his Favour all treat the undead differently.
    One place for the answer keeps them in agreement.

Description:
    Undead is stateless and reads the tags of the monster template.
    It works for raised and summoned creatures too.
    The hero is never undead in this sense.
"""

from __future__ import annotations

from aog.ecs.entity import Entity
from aog.ecs.world import World

UNDEAD = "undead"


class Undead:
    @staticmethod
    def is_one(world: World, monster: Entity) -> bool:
        body = monster.monster
        return body is not None and UNDEAD in world.content.monsters[body.kind].tags
