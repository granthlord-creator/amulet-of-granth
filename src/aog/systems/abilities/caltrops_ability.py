"""
Classes or Structs:
    CaltropsAbility: Scatters spikes that hurt every enemy stepping on them.

Purpose:
    This module gives the Rogue something to put between itself and a chaser.
    Spikes do nothing to an enemy that stands still, but every step onto one hurts.
    Together with Poisoned Blade they make running after the Rogue a very bad idea.

Description:
    CaltropsAbility lays a ground zone and fixes its power from the hero's normal hit.
    The Caltrops rules deal the damage whenever an enemy enters a covered tile.
    The quick key aims at the nearest enemy, since it has to walk out over the spikes.
"""

from __future__ import annotations

from aog.core.base_event import BaseEvent
from aog.core.types import Point
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.systems.abilities.base_ground_ability import BaseGroundAbility
from aog.systems.crafts.constants import (
    CALTROPS,
    CALTROPS_COLOR,
    CALTROPS_PCT,
    CALTROPS_TURNS,
    TOSS_RANGE,
)
from aog.systems.echo.echo_rules import EchoRules
from aog.systems.facts.damage_forecast import DamageForecast
from aog.systems.facts.fact import HARM, Fact
from aog.systems.facts.fact_text import FactText
from aog.systems.stats_system import StatsSystem
from aog.systems.zones.zone_system import ZoneSystem


class CaltropsAbility(BaseGroundAbility):
    key = CALTROPS
    display_name = "Caltrops"
    summary = "Spikes that hurt with every step."
    cooldown = 12
    description = (
        "Spikes that hurt with every step. Poisoned Blade's poison hurts twice for that step."
    )
    glyph = "CA"
    icon_color = CALTROPS_COLOR
    max_range = TOSS_RANGE

    def __init__(self, stats: StatsSystem, zones: ZoneSystem) -> None:
        self._stats = stats
        self._zones = zones

    def facts(
        self, world: World, player: Entity, forecast: DamageForecast
    ) -> tuple[Fact, ...]:
        return (
            Fact("Damage", f"{self.power(player)} a step", HARM),
            FactText.duration(CALTROPS_TURNS),
            Fact("Area", FactText.square(1)),
        )

    def power(self, player: Entity) -> int:
        """Half of the hero's average hit, before the enemy's Defense."""
        normal = self._stats.derive(player).phys_min + 1
        return max(1, EchoRules.dealt(player, normal * CALTROPS_PCT // 100))

    def activate(
        self, world: World, player: Entity, events: list[BaseEvent], tile: Point | None = None
    ) -> int:
        assert tile is not None
        self._zones.create(
            world,
            player,
            CALTROPS,
            self.patch(world, player, tile),
            CALTROPS_TURNS,
            events,
            power=self.power(player),
            color=CALTROPS_COLOR,
            data={"x": tile[0], "y": tile[1]},
        )
        world.log("You scatter caltrops over the floor.")
        return self._stats.move_time(player)
