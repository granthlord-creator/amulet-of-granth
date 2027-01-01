"""
Classes or Structs:
    PilgrimGround: The Holy Ground that walks with a Paladin's Echo.

Purpose:
    This module lays and moves the second Holy Ground that a rewinding Paladin gets.
    It is a zone of its own, so the ground a Paladin blesses by hand still works beside it.
    Chained enemies are pulled along when it moves, because they can't leave it.

Description:
    PilgrimGround is stateless and works on a normal GroundZone with its own key.
    The hero owns the zone, so it burns at full strength and the hero's talents count for it.
    The zone's data has the same entries as any other Holy Ground, which the art relies on.
"""

from __future__ import annotations

from aog.core.base_event import BaseEvent
from aog.core.types import Point
from aog.ecs.entity import Entity
from aog.ecs.ground_zone import GroundZone
from aog.ecs.world import World
from aog.events.entity_moved_event import EntityMovedEvent
from aog.systems.abilities.ability_targeting import AbilityTargeting
from aog.systems.crafts.constants import CHAINED, HOLY_BURN_PCT, HOLY_COLOR, HOLY_ZONE
from aog.systems.crafts.holy_ground_rules import BURN, FOLLOWS, LASTING, HolyGroundRules
from aog.systems.echo.constants import PILGRIMAGE
from aog.systems.stats_system import StatsSystem
from aog.systems.zones.zone_system import ZoneSystem

# Set on a Sanctuary in its last burning turn.
FADING = "fading"


class PilgrimGround:
    @staticmethod
    def of(world: World) -> GroundZone | None:
        return next((z for z in world.zones if z.effect_key == PILGRIMAGE), None)

    @classmethod
    def lay(
        cls,
        world: World,
        stats: StatsSystem,
        zones: ZoneSystem,
        here: Point,
        turns: int,
        events: list[BaseEvent],
    ) -> GroundZone:
        hero = world.hero
        burn = max(1, stats.max_hp(hero) * HOLY_BURN_PCT // 100)
        data = HolyGroundRules.data(hero, stats.modifiers.of(hero), burn)
        data |= {"x": here[0], "y": here[1], FOLLOWS: 0}
        data.setdefault("spell", HOLY_ZONE)
        tiles = HolyGroundRules.tiles(world, data)
        return zones.create(
            world, hero, PILGRIMAGE, tiles, turns, events, power=burn, color=HOLY_COLOR, data=data
        )

    @classmethod
    def carry(
        cls, world: World, zone: GroundZone, step: Point, events: list[BaseEvent]
    ) -> None:
        """Move the ground to this tile, together with everyone who is chained to it."""
        dx, dy = step[0] - int(zone.data["x"]), step[1] - int(zone.data["y"])
        cls._drag(world, zone, (dx, dy), events)
        zone.data["x"], zone.data["y"] = step
        zone.tiles = HolyGroundRules.tiles(world, zone.data)

    @staticmethod
    def _drag(
        world: World, zone: GroundZone, way: tuple[int, int], events: list[BaseEvent]
    ) -> None:
        bound = [
            m
            for m in world.monsters()
            if CHAINED in m.status.buffs and zone.covers(m.position.point)
        ]
        # Whoever is in front moves first and so makes room for the next one.
        bound.sort(key=lambda m: (-m.position.x * way[0] - m.position.y * way[1], m.eid))
        for monster in bound:
            x, y = start = monster.position.point
            spot = (x + way[0], y + way[1])
            if spot != start and AbilityTargeting.is_free(world, spot):
                monster.position.move_to(*spot)
                events.append(EntityMovedEvent(monster.eid, *start))

    @classmethod
    def under(cls, world: World, body: Entity) -> bool:
        zone = cls.of(world)
        return zone is not None and zone.covers(body.position.point)

    @classmethod
    def renew(cls, world: World, hero: Entity) -> bool:
        """Start the turns of the pilgrimage again when the hero stands on its ground."""
        zone, echo = cls.of(world), world.echo
        if zone is None or echo is None or not echo.active or not cls.under(world, hero):
            return False
        echo.left = max(echo.left, echo.span)
        zone.data.pop(FADING, None)
        zone.turns_left, zone.power = echo.left, int(zone.data[BURN])
        return True

    @staticmethod
    def lasts(zone: GroundZone) -> bool:
        """Whether the hero's Sanctuary keeps this ground until they leave it."""
        return bool(zone.data.get(LASTING))

    @staticmethod
    def banish(world: World) -> None:
        world.zones = [z for z in world.zones if z.effect_key != PILGRIMAGE]
