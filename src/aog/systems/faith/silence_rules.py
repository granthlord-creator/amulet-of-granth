"""
Classes or Structs:
    SilenceRules: Tells whether a tile lies in a patch of silence.

Purpose:
    This module is the one answer to whether a sound can be made somewhere.
    Spells, calls, drums, bells and loud blows all ask it first.
    It works the same for the hero and for monsters.

Description:
    SilenceRules is a stateless helper that looks for silence zones in the world.
    The zones are laid by the SilenceAbility and run out through the ZoneSystem.
    No dice are rolled, so replays and rewinds stay exact.
"""

from __future__ import annotations

from aog.core.types import Point
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.systems.faith.constants import GAGGED, SILENCE


class SilenceRules:
    @staticmethod
    def gagged(world: World, monster: Entity) -> bool:
        """Whether this monster can neither cast nor call right now."""
        return GAGGED in monster.status.buffs or SilenceRules.muted(world, monster.position.point)

    @staticmethod
    def muted(world: World, point: Point) -> bool:
        """Nothing on this tile can make a sound."""
        return any(z.effect_key == SILENCE and z.covers(point) for z in world.zones)
