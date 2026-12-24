"""
Classes or Structs:
    SlammerBehaviour: Raises its weapon and marks every tile around itself.

Purpose:
    This module gives huge monsters a blow that must be walked away from.
    One step back always leaves the marked tiles unless the player is cornered.
    Between slams the monster fights like any other.

Description:
    SlammerBehaviour is a Strategy that MonsterBrain runs for the slammer behaviour.
    It lays the same slam zone that Old Grumhold uses, with its own strength.
    SlamZoneEffect lands the blow when the zone runs out.
"""

from __future__ import annotations

from aog.ai.behaviours.base_behaviour import BaseBehaviour
from aog.ai.behaviours.constants import OGRE_SLAM_COOLDOWN, OGRE_SLAM_PCT
from aog.core.base_event import BaseEvent
from aog.core.fan_shape import RING
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.systems.bosses.constants import SLAM_COLOR, SLAM_KEY, SLAM_TURNS, SLAM_ZONE
from aog.systems.zones.zone_system import ZoneSystem


class SlammerBehaviour(BaseBehaviour):
    def __init__(self, zones: ZoneSystem) -> None:
        self._zones = zones

    def try_act(self, world: World, monster: Entity, events: list[BaseEvent]) -> bool:
        if self._zones.waiting(world, monster, SLAM_ZONE):
            return True
        position = monster.position
        near = position.distance_to(world.player.position) == 1
        if SLAM_KEY in monster.status.buffs or not near:
            return False
        tiles = tuple((position.x + dx, position.y + dy) for dx, dy in RING)
        self._zones.create(
            world,
            monster,
            SLAM_ZONE,
            tiles,
            SLAM_TURNS,
            events,
            power=OGRE_SLAM_PCT,
            color=SLAM_COLOR,
        )
        monster.status.buffs[SLAM_KEY] = OGRE_SLAM_COOLDOWN
        world.log(f"The {monster.name} raises its fists!", heard=True)
        return True
