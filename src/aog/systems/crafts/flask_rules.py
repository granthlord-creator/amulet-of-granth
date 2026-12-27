"""
Classes or Structs:
    FlaskRules: Lays the pools and clouds that an Alchemist's flasks leave behind.

Purpose:
    This module knows what stays on the floor after a flask or a bomb has burst.
    Tar only becomes dangerous when a bomb sets it on fire.
    A bomb with a potion in it can leave a cloud that keeps the potion working.

Description:
    FlaskRules creates ground zones through ZoneSystem, and the zone effects do the rest.
    Damage is worked out when the flask bursts, so later changes to the hero don't matter.
    A cloud remembers its potion in the zone data, which also picks its drawing.
"""

from __future__ import annotations

from aog.core.base_event import BaseEvent
from aog.core.types import Point
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.systems.crafts.brew_rules import BrewRules
from aog.systems.crafts.constants import (
    ACID,
    ACID_COLOR,
    ACID_POWER,
    ACID_TURNS,
    BURNING_TAR,
    CLOUD,
    CLOUD_TURNS,
    CLOUDS,
    TAR,
    TAR_COLOR,
    TAR_FIRE_COLOR,
    TAR_FIRE_POWER,
    TAR_FIRE_TURNS,
    TAR_TURNS,
)
from aog.systems.echo.echo_rules import EchoRules
from aog.systems.stats_system import StatsSystem
from aog.systems.zones.zone_system import ZoneSystem


class FlaskRules:
    def __init__(self, stats: StatsSystem, zones: ZoneSystem) -> None:
        self._stats = stats
        self._zones = zones

    def power(self, player: Entity, base: int) -> int:
        """Damage of a pool each turn, from its base power."""
        return max(1, EchoRules.dealt(player, self._stats.ability_damage(player, base)))

    def spill_tar(
        self,
        world: World,
        player: Entity,
        tile: Point,
        tiles: tuple[Point, ...],
        events: list[BaseEvent],
    ) -> None:
        data: dict[str, int | str] = {"x": tile[0], "y": tile[1]}
        self._zones.create(
            world, player, TAR, tiles, TAR_TURNS, events, color=TAR_COLOR, data=data
        )

    def spill_acid(
        self,
        world: World,
        player: Entity,
        tile: Point,
        tiles: tuple[Point, ...],
        events: list[BaseEvent],
    ) -> None:
        self._zones.create(
            world,
            player,
            ACID,
            tiles,
            ACID_TURNS,
            events,
            power=self.power(player, ACID_POWER),
            color=ACID_COLOR,
            data={"x": tile[0], "y": tile[1]},
        )

    def ignite(
        self, world: World, player: Entity, area: tuple[Point, ...], events: list[BaseEvent]
    ) -> None:
        """Set every pool of tar on fire that a bomb has touched."""
        lit = [z for z in world.zones if z.effect_key == TAR and set(z.tiles) & set(area)]
        for tar in lit:
            world.zones.remove(tar)
            self._zones.create(
                world,
                player,
                BURNING_TAR,
                tar.tiles,
                TAR_FIRE_TURNS,
                events,
                power=self.power(player, TAR_FIRE_POWER),
                color=TAR_FIRE_COLOR,
                data=tar.data,
            )
        if lit:
            world.log("The tar goes up in flames!")

    def cloud(
        self,
        world: World,
        player: Entity,
        tile: Point,
        area: tuple[Point, ...],
        brew: str,
        brews: BrewRules,
        events: list[BaseEvent],
    ) -> None:
        """Leave a cloud of the potion that was in the bomb."""
        art, color = CLOUDS[brew]
        self._zones.create(
            world,
            player,
            CLOUD,
            area,
            CLOUD_TURNS,
            events,
            power=brews.poison_power(player),
            color=color,
            data={"x": tile[0], "y": tile[1], "spell": art, "brew": brew},
        )
