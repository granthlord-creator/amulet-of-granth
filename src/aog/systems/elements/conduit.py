"""
Classes or Structs:
    Conduit: Finds the crystal that the hero's next spells come from.

Purpose:
    This module lets an Elementalist cast around a corner or from behind the enemy.
    While the crystal stands, spells start there whenever they can reach their goal from it.
    Otherwise they start at the hero as usual, so the crystal never gets in the way.

Description:
    The crystal is a ground zone of one tile that harms nobody.
    The hero and an Echo each have their own, told apart by the owner of the zone.
    Conduit is stateless and only answers questions.
"""

from __future__ import annotations

from aog.core.types import Point
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.systems.elements.constants import CONDUIT
from aog.world.line_of_fire import LineOfFire


class Conduit:
    @staticmethod
    def tile(world: World, hero: Entity) -> Point | None:
        """Where the hero's crystal stands, or None without one."""
        if not hero.is_player:
            return None
        own = (z for z in world.zones if z.effect_key == CONDUIT and z.owner_eid == hero.eid)
        return next((zone.tiles[0] for zone in own if zone.tiles), None)

    @classmethod
    def muzzle(cls, world: World, hero: Entity, aim: Point, reach: int) -> Point:
        """The tile a missile starts from: the crystal if it can hit the aim, else the hero."""
        crystal = cls.tile(world, hero)
        if crystal is not None and LineOfFire.clear_shot(world.game_map, crystal, aim, reach):
            return crystal
        return hero.position.point
