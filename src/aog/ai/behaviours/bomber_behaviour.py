"""
Classes or Structs:
    BomberBehaviour: Throws bombs that explode two turns after they land.

Purpose:
    This module makes the player keep moving and use bombs against their owner's friends.
    The marked tiles always leave two steps to get away.
    A bomber never throws a bomb that would reach itself.

Description:
    BomberBehaviour is a Strategy that MonsterBrain runs for the bomber behaviour.
    It lays a bomb zone through ZoneSystem, and BombZoneEffect resolves the explosion.
    Between throws it returns False, so ShooterBehaviour keeps its distance.
"""
from __future__ import annotations

from aog.ai.behaviours.base_behaviour import BaseBehaviour
from aog.ai.behaviours.constants import BOMB_COOLDOWN, BOMB_KEY, BOMB_RANGE
from aog.core.base_event import BaseEvent
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.systems.bombs.constants import BOMB_COLOR, BOMB_RADIUS, BOMB_TURNS, BOMB_ZONE
from aog.systems.zones.zone_system import ZoneSystem


class BomberBehaviour(BaseBehaviour):
    def __init__(self, zones: ZoneSystem) -> None:
        self._zones = zones

    def try_act(self, world: World, monster: Entity, events: list[BaseEvent]) -> bool:
        distance = monster.position.distance_to(world.player.position)
        if BOMB_KEY in monster.status.buffs or not BOMB_RADIUS < distance <= BOMB_RANGE:
            return False
        if not world.spotted(monster):
            return False
        x, y = world.player.position.point
        reach = range(-BOMB_RADIUS, BOMB_RADIUS + 1)
        tiles = tuple((x + dx, y + dy) for dx in reach for dy in reach)
        power = monster.combat.base_attack
        self._zones.create(
            world,
            monster,
            BOMB_ZONE,
            tiles,
            BOMB_TURNS,
            events,
            power=power,
            color=BOMB_COLOR,
            data={"x": x, "y": y},
            hurts_all=True,
        )
        monster.awareness.last_seen = (x, y)
        monster.status.buffs[BOMB_KEY] = BOMB_COOLDOWN
        world.log(f"The {monster.name} throws a bomb!", heard=True)
        return True
