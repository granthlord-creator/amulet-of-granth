"""
Classes or Structs:
    QueenAttacks: Starts each of the five attacks of the Queen.

Purpose:
    This module knows how every attack of the Queen begins.
    Her behaviour only has to decide which one fits the moment.
    Each start also sets the cooldown and the calm that follows it.

Description:
    QueenAttacks is a Facade over the ground zones and the projectiles.
    Marked attacks lay a zone that lands later, and thrown ones use the ordinary spell missiles.
    The calm lasts as long as the attack is on its way, plus the turns in which she only walks.
"""

from __future__ import annotations

import math

import numpy as np
import tcod

from aog.core.base_event import BaseEvent
from aog.core.fan_shape import RING
from aog.core.types import Point
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.events.queen_acted_event import QueenActedEvent
from aog.systems.court import constants as c
from aog.systems.projectiles.projectile_system import ProjectileSystem
from aog.systems.spells.constants import MISSILE_PAYLOAD, SCALE_BASE
from aog.systems.zones.zone_system import ZoneSystem
from aog.world.line_of_fire import LineOfFire

HANDS_AREA = tuple((dx, dy) for dx in (-1, 0, 1) for dy in (-1, 0, 1))


class QueenAttacks:
    def __init__(self, zones: ZoneSystem, projectiles: ProjectileSystem) -> None:
        self._zones = zones
        self._projectiles = projectiles

    def busy(self, world: World, queen: Entity) -> bool:
        """She stands still while she swings her train or lifts her veil."""
        return any(self._zones.waiting(world, queen, z) for z in (c.SWEEP_ZONE, c.VEIL_ZONE))

    def sweep(self, world: World, queen: Entity, events: list[BaseEvent]) -> None:
        x, y = queen.position.point
        tiles = tuple((x + dx, y + dy) for dx, dy in RING)
        self._mark(world, queen, c.SWEEP_ZONE, tiles, c.SWEEP_TURNS, c.SWEEP_PCT, events)
        self._rest(queen, c.SWEEP_KEY, c.SWEEP_COOLDOWN, c.SWEEP_TURNS)

    def hands(self, world: World, queen: Entity, events: list[BaseEvent]) -> None:
        x, y = world.player.position.point
        tiles = tuple((x + dx, y + dy) for dx, dy in HANDS_AREA)
        self._mark(world, queen, c.HANDS_ZONE, tiles, c.HANDS_TURNS, c.HANDS_POWER, events)
        self._rest(queen, c.HANDS_KEY, c.HANDS_COOLDOWN, c.HANDS_TURNS)

    def veil(self, world: World, queen: Entity, events: list[BaseEvent]) -> None:
        tiles = self.seen_from(world, queen.position.point)
        self._mark(world, queen, c.VEIL_ZONE, tiles, c.VEIL_TURNS, c.VEIL_POWER, events)
        events.append(QueenActedEvent(queen.eid, c.UNVEIL_ACT))
        self._rest(queen, c.VEIL_KEY, c.VEIL_COOLDOWN, c.VEIL_TURNS)

    def roses(self, world: World, queen: Entity, events: list[BaseEvent]) -> None:
        for degrees in (0, -c.ROSE_SPREAD, c.ROSE_SPREAD):
            aim = self._turned(queen.position.point, world.player.position.point, degrees)
            path = LineOfFire.trace(world.game_map, queen.position.point, aim, c.FAR_REACH)
            self._throw(world, queen, c.ROSE_SPELL, path, events)
        self._rest(queen, c.ROSES_KEY, c.ROSES_COOLDOWN, c.ROSE_FLIGHT)

    def flame(self, world: World, queen: Entity, events: list[BaseEvent]) -> None:
        here, aim = queen.position.point, world.player.position.point
        path = LineOfFire.trace(world.game_map, here, aim, c.FAR_REACH)
        self._throw(world, queen, c.FLAME_SPELL, LineOfFire.until(path, aim), events)
        self._rest(queen, c.FLAME_KEY, c.FLAME_COOLDOWN, c.FLAME_FLIGHT)

    @staticmethod
    def seen_from(world: World, point: Point) -> tuple[Point, ...]:
        """Every floor tile in sight of a point, however far away it is."""
        seen = tcod.map.compute_fov(
            world.game_map.transparent,
            point,
            radius=0,
            algorithm=tcod.constants.FOV_SYMMETRIC_SHADOWCAST,
        )
        found = np.argwhere(seen & world.game_map.walkable)
        return tuple((int(x), int(y)) for x, y in found)

    @staticmethod
    def _turned(start: Point, aim: Point, degrees: int) -> Point:
        angle = math.atan2(aim[1] - start[1], aim[0] - start[0]) + math.radians(degrees)
        if not degrees:
            return aim
        far = c.FAR_REACH
        return (
            start[0] + round(math.cos(angle) * far),
            start[1] + round(math.sin(angle) * far),
        )

    def _mark(
        self,
        world: World,
        queen: Entity,
        zone: str,
        tiles: tuple[Point, ...],
        turns: int,
        power: int,
        events: list[BaseEvent],
    ) -> None:
        self._zones.create(
            world, queen, zone, tiles, turns, events, power=power, color=c.QUEEN_RED
        )

    def _throw(
        self,
        world: World,
        queen: Entity,
        spell: str,
        path: tuple[Point, ...],
        events: list[BaseEvent],
    ) -> None:
        template = world.content.spells[spell]
        self._projectiles.launch(
            world,
            queen,
            MISSILE_PAYLOAD,
            path,
            template.speed,
            events,
            power=SCALE_BASE,
            color=template.color,
            style=template.style,
            data={"spell": spell},
        )

    @staticmethod
    def _rest(queen: Entity, key: str, cooldown: int, under_way: int) -> None:
        queen.status.buffs[key] = cooldown
        queen.status.buffs[c.CALM_KEY] = under_way + c.CALM_TURNS
