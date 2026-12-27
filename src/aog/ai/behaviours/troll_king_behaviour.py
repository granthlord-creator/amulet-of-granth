"""
Classes or Structs:
    TrollKingBehaviour: Fights like Old Grumhold, with slams, rage and smashed braziers.

Purpose:
    This module gives the Dungeon's boss his own way of fighting.
    His slam forces heroes to move, and his rage takes their fire away.
    Ordinary hits, boulders and chasing stay with the shared monster code.

Description:
    TrollKingBehaviour is a Strategy tried before the ordinary chase.
    A slam lays a marked ground zone, and he stands still until it lands.
    Waiting times live in his buffs, so rewinding and saving need nothing extra.
"""

from __future__ import annotations

from aog.ai.behaviours.base_behaviour import BaseBehaviour
from aog.ai.path_finder import PathFinder
from aog.core.base_event import BaseEvent
from aog.core.fan_shape import fan_tiles
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.events.entity_moved_event import EntityMovedEvent
from aog.events.status_applied_event import StatusAppliedEvent
from aog.systems.bosses.brazier_system import BrazierSystem
from aog.systems.bosses.constants import (
    ENRAGE_HEALTH_PCT,
    SLAM_COLOR,
    SLAM_COOLDOWN,
    SLAM_KEY,
    SLAM_PCT,
    SLAM_TURNS,
    SLAM_ZONE,
    SMASH_COOLDOWN,
    SMASH_KEY,
    SMASH_RANGE,
)
from aog.systems.crafts.light_chains import LightChains
from aog.systems.zones.zone_system import ZoneSystem


class TrollKingBehaviour(BaseBehaviour):
    def __init__(self, zones: ZoneSystem) -> None:
        self._zones = zones
        self._braziers = BrazierSystem(zones)

    def try_act(self, world: World, monster: Entity, events: list[BaseEvent]) -> bool:
        assert monster.monster is not None
        brain, buffs = monster.monster.brain, monster.status.buffs
        if not brain.provoked:
            brain.provoked = True
            world.log(f'{monster.name}: "Who let dinner walk in here?"', heard=True)
        monster.awareness.last_seen = world.player.position.point
        if self._zones.waiting(world, monster, SLAM_ZONE):
            return True
        weak = monster.health.hp * 100 <= monster.health.base_max_hp * ENRAGE_HEALTH_PCT
        if weak and not brain.enraged:
            brain.enraged = True
            events.append(StatusAppliedEvent(monster.eid, "enraged", 0))
            world.log(f'{monster.name} roars: "No more fire in MY hall!"', heard=True)
            return True
        if brain.enraged and SMASH_KEY not in buffs:
            if self._hunt_brazier(world, monster, events):
                return True
        return self._try_slam(world, monster, events)

    def _hunt_brazier(self, world: World, monster: Entity, events: list[BaseEvent]) -> bool:
        """Smash a lit brazier, or walk to one that is near unless the hero is in his face."""
        found = self._braziers.nearest(world, monster, SMASH_RANGE)
        if found is None:
            return False
        distance, tile = found
        if distance <= 1:
            self._braziers.smash(world, monster, tile)
            monster.status.buffs[SMASH_KEY] = SMASH_COOLDOWN
            return True
        position = monster.position
        if position.distance_to(world.player.position) <= 1:
            return False
        open_floor = world.game_map.walkable.copy()
        open_floor[tile] = True
        others = [m.position.point for m in world.monsters() if m is not monster]
        path = PathFinder.path(open_floor, position.point, tile, others)
        if not path or world.blocker_at(*path[0]) is not None:
            return False
        if LightChains.holds(world, monster, path[0]):
            return False
        events.append(EntityMovedEvent(monster.eid, position.x, position.y))
        position.move_to(*path[0])
        return True

    def _try_slam(self, world: World, monster: Entity, events: list[BaseEvent]) -> bool:
        position, target = monster.position, world.player.position
        if SLAM_KEY in monster.status.buffs or position.distance_to(target) != 1:
            return False
        direction = (target.x - position.x, target.y - position.y)
        tiles = fan_tiles(position.point, direction)
        self._zones.create(
            world,
            monster,
            SLAM_ZONE,
            tiles,
            SLAM_TURNS,
            events,
            power=SLAM_PCT,
            color=SLAM_COLOR,
        )
        monster.status.buffs[SLAM_KEY] = SLAM_COOLDOWN
        world.log(f"{monster.name} raises his club!", heard=True)
        return True
