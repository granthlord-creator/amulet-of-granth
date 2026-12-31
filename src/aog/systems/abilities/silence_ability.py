"""
Classes or Structs:
    SilenceAbility: Lays a patch of ground where nothing makes a sound.

Purpose:
    This module lets a follower of Sister Hush switch off spells, drums and calls for help.
    It also hides the noise of a fight from sleepers nearby.
    The hero can't cast in it either, so where it lies matters.

Description:
    SilenceAbility is a ground ability Strategy that creates a silence zone.
    The zone does nothing by itself, because SilenceRules is asked wherever a sound is made.
    The ZoneSystem counts its turns and removes it.
"""

from __future__ import annotations

from aog.core.base_event import BaseEvent
from aog.core.types import Point
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.systems.abilities.base_ground_ability import BaseGroundAbility
from aog.systems.facts.damage_forecast import DamageForecast
from aog.systems.facts.fact import Fact
from aog.systems.facts.fact_text import FactText
from aog.systems.faith.constants import (
    SILENCE,
    SILENCE_RADIUS,
    SILENCE_RANGE,
    SILENCE_TURNS,
)
from aog.systems.stats_system import StatsSystem
from aog.systems.zones.zone_system import ZoneSystem
from aog.world.blast_area import BlastArea


class SilenceAbility(BaseGroundAbility):
    key = SILENCE
    display_name = "Silence"
    summary = "No spells or calls in an area."
    cooldown = 25
    description = "Nothing in the area can cast, call or make a noise. That includes you."
    glyph = "SI"
    icon_color = (150, 170, 230)
    max_range = SILENCE_RANGE

    def __init__(self, stats: StatsSystem, zones: ZoneSystem) -> None:
        self._stats = stats
        self._zones = zones

    def facts(
        self, world: World, player: Entity, forecast: DamageForecast
    ) -> tuple[Fact, ...]:
        return (Fact("Area", FactText.square(SILENCE_RADIUS)), FactText.duration(SILENCE_TURNS))

    def patch(self, world: World, player: Entity, tile: Point) -> tuple[Point, ...]:
        return BlastArea.square(world.game_map, tile, SILENCE_RADIUS)

    def activate(
        self, world: World, player: Entity, events: list[BaseEvent], tile: Point | None = None
    ) -> int:
        assert tile is not None
        area = self.patch(world, player, tile)
        self._zones.create(
            world, player, SILENCE, area, SILENCE_TURNS, events, color=self.icon_color
        )
        world.log("Every sound stops.")
        return self._stats.move_time(player)
