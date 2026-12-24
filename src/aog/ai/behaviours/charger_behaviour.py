"""
Classes or Structs:
    ChargerBehaviour: Lowers its head and marks the straight lane it will run down.

Purpose:
    This module lets a monster close the gap to archers and casters.
    The marked lane gives the player one turn to step aside.
    Fighting it at arm's length avoids the charge altogether.

Description:
    ChargerBehaviour is a Strategy that MonsterBrain runs for the charger behaviour.
    It needs a clear straight or diagonal line to its prey and lays a zone through ZoneSystem.
    While the zone waits the monster stands still, and ChargeZoneEffect does the running.
"""

from __future__ import annotations

from aog.ai.behaviours.base_behaviour import BaseBehaviour
from aog.core.base_event import BaseEvent
from aog.core.types import Point
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.systems.charges.constants import (
    CHARGE_COLOR,
    CHARGE_COOLDOWN,
    CHARGE_KEY,
    CHARGE_REACH,
    CHARGE_TURNS,
    CHARGE_ZONE,
)
from aog.systems.zones.zone_system import ZoneSystem


class ChargerBehaviour(BaseBehaviour):
    def __init__(self, zones: ZoneSystem) -> None:
        self._zones = zones

    def try_act(self, world: World, monster: Entity, events: list[BaseEvent]) -> bool:
        if self._zones.waiting(world, monster, CHARGE_ZONE):
            return True
        if CHARGE_KEY in monster.status.buffs or not world.spotted(monster):
            return False
        lane = self._lane(world, monster)
        if not lane:
            return False
        x, y = monster.position.point
        self._zones.create(
            world,
            monster,
            CHARGE_ZONE,
            lane,
            CHARGE_TURNS,
            events,
            color=CHARGE_COLOR,
            data={"x": x, "y": y},
        )
        monster.awareness.last_seen = world.player.position.point
        monster.status.buffs[CHARGE_KEY] = CHARGE_COOLDOWN
        world.log(f"The {monster.name} lowers its head to charge!", heard=True)
        return True

    @staticmethod
    def _lane(world: World, monster: Entity) -> tuple[Point, ...]:
        """The open tiles ahead, or nothing when the prey is not in reach of a straight run."""
        x, y = monster.position.point
        dx, dy = world.player.position.x - x, world.player.position.y - y
        distance = max(abs(dx), abs(dy))
        if not 2 <= distance <= CHARGE_REACH or (dx and dy and abs(dx) != abs(dy)):
            return ()
        step = (dx // distance, dy // distance)
        lane: list[Point] = []
        for n in range(1, CHARGE_REACH + 1):
            tile = (x + step[0] * n, y + step[1] * n)
            if not world.game_map.in_bounds(*tile) or not world.game_map.walkable[tile]:
                break
            if n < distance and world.blocker_at(*tile) is not None:
                break
            lane.append(tile)
        return tuple(lane) if len(lane) >= distance else ()
