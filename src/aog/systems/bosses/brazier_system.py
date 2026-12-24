"""
Classes or Structs:
    BrazierSystem: Kicks braziers over and puts them out.

Purpose:
    This module turns the braziers of a boss hall into a weapon for every class.
    The hero can spill the coals, and an angry troll can smash the fire out.
    Each brazier works once, so wasting them has a price.

Description:
    BrazierSystem keeps no state, because the lit braziers live in the world.
    A kick lays a ground zone of coals in a half circle on the far side.
    Anyone who stands in the coals burns, whoever spilled them.
"""

from __future__ import annotations

from aog.core.base_event import BaseEvent
from aog.core.fan_shape import fan_tiles
from aog.core.types import Point
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.systems.bosses.constants import (
    COALS_COLOR,
    COALS_POWER,
    COALS_SPREAD,
    COALS_TURNS,
    COALS_ZONE,
)
from aog.systems.zones.zone_system import ZoneSystem


class BrazierSystem:
    def __init__(self, zones: ZoneSystem) -> None:
        self._zones = zones

    def kick(self, world: World, kicker: Entity, tile: Point, events: list[BaseEvent]) -> bool:
        """Spill a lit brazier away from the kicker; False when there is none to spill."""
        if tile not in world.braziers:
            return False
        world.braziers.discard(tile)
        x, y = kicker.position.point
        self._zones.create(
            world,
            kicker,
            COALS_ZONE,
            fan_tiles(tile, (tile[0] - x, tile[1] - y), COALS_SPREAD),
            COALS_TURNS,
            events,
            power=COALS_POWER,
            color=COALS_COLOR,
            hurts_all=True,
        )
        world.log("You kick the brazier over. Burning coals spill out!")
        return True

    @staticmethod
    def nearest(world: World, monster: Entity, reach: int) -> tuple[int, Point] | None:
        """The closest lit brazier within reach and how many steps away it is."""
        x, y = monster.position.point
        spots = ((max(abs(p[0] - x), abs(p[1] - y)), p) for p in world.braziers)
        return min((spot for spot in spots if spot[0] <= reach), default=None)

    @staticmethod
    def smash(world: World, monster: Entity, tile: Point) -> None:
        world.braziers.discard(tile)
        world.log(f"{monster.name} smashes a brazier, and its fire dies.", heard=True)
