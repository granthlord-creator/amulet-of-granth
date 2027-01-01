"""
Classes or Structs:
    ShieldOfFaith: Keeps arrows and spells out of a Holy Ground.

Purpose:
    This module gives the Paladin an answer to archers and casters.
    While the shield is up, nothing they send can enter the blessed floor.
    An enemy who already stands on it is inside, so its magic still works.

Description:
    ShieldOfFaith is stateless and compares the tile of the source with the tile it aims at.
    ProjectileSystem asks before a shot flies on, and SpellExecutor before a spell strikes.
    The waiting time is a buff on the hero, so it runs out like every other buff.
"""

from __future__ import annotations

from aog.core.base_event import BaseEvent
from aog.core.types import Point
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.events.status_applied_event import StatusAppliedEvent
from aog.systems.crafts.constants import FAITH, FAITH_HELD, HOLY_GROUNDS


class ShieldOfFaith:
    @staticmethod
    def blocks(world: World, source: Point, goal: Point) -> bool:
        """Whether the edge of a shielded ground lies between these two tiles."""
        for zone in world.zones:
            if zone.effect_key not in HOLY_GROUNDS or not zone.covers(goal) or zone.covers(source):
                continue
            owner = world.actor(zone.owner_eid)
            if owner is not None and FAITH in owner.status.buffs:
                return True
        return False

    @classmethod
    def holds_back(
        cls,
        world: World,
        source: Point,
        caster: Entity,
        victim: Entity,
        name: str,
        events: list[BaseEvent],
    ) -> bool:
        """Stop an enemy spell at the edge of the ground, and say so."""
        if caster.is_player or not victim.is_player:
            return False
        if not cls.blocks(world, source, victim.position.point):
            return False
        events.append(StatusAppliedEvent(victim.eid, FAITH_HELD, 0))
        world.log(f"The light holds back the {caster.name}'s {name}.", heard=True)
        return True
