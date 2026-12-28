"""
Classes or Structs:
    SpellAim: Finds the best tile for a spell that nobody aims by hand.

Purpose:
    This module lets an Echo cast a spell the player never aimed.
    It prefers the tile that catches the most enemies and then the nearest one.
    Spells that work around the caster need no aim and always go off.

Description:
    SpellAim asks SpellTargeting about every visible enemy's tile, so all rules of reach hold.
    A missile is judged by the enemies on its whole path.
    Ties are broken by distance and entity number, which keeps replays exact.
"""

from __future__ import annotations

from aog.content.spell_template import SpellTemplate
from aog.core.types import Point
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.systems.spells.spell_targeting import SpellTargeting


class SpellAim:
    @staticmethod
    def best(
        world: World, caster: Entity, template: SpellTemplate, targeting: SpellTargeting
    ) -> Point | None:
        here = caster.position
        if template.is_self_cast:
            return here.point
        best: tuple[int, int, int, Point] | None = None
        for foe in world.monsters():
            tile = foe.position.point
            if not world.spotted(foe) or targeting.problem(world, caster, template, tile):
                continue
            if template.is_projectile:
                area = targeting.path(world, caster, template, tile)
            else:
                area = targeting.area(world, caster, template, tile)
            caught = sum(m.position.point in area for m in world.monsters())
            rank = (-caught, foe.position.distance_to(here), foe.eid, tile)
            best = rank if best is None else min(best, rank)
        return None if best is None else best[3]
