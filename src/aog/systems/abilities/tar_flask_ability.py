"""
Classes or Structs:
    TarFlaskAbility: Throws a flask of sticky tar.

Purpose:
    This module holds a group together until the next bomb is ready.
    The tar alone does no damage, but a bomb turns it into a fire.
    That gives the Alchemist something to do between two bombs.

Description:
    TarFlaskAbility covers the 3x3 tiles around the chosen one, up to the walls.
    FlaskRules lays the pool as a ground zone.
    StickyTar slows the enemies in it, and BombAbility sets it on fire.
"""

from __future__ import annotations

from aog.core.base_event import BaseEvent
from aog.core.types import Point
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.systems.abilities.base_ground_ability import BaseGroundAbility
from aog.systems.crafts.constants import (
    FLASK_RANGE,
    TAR,
    TAR_COLOR,
    TAR_FIRE_POWER,
    TAR_FIRE_TURNS,
    TAR_TURNS,
)
from aog.systems.crafts.flask_rules import FlaskRules
from aog.systems.facts.damage_forecast import DamageForecast
from aog.systems.facts.fact import HARM, Fact
from aog.systems.facts.fact_text import FactText
from aog.systems.stats_system import StatsSystem


class TarFlaskAbility(BaseGroundAbility):
    key = TAR
    magic = True
    display_name = "Tar Flask"
    summary = "Sticky tar that a bomb sets on fire."
    cooldown = 12
    description = "Every step in the tar takes twice as long. Your next bomb sets it on fire."
    glyph = "TF"
    icon_color = TAR_COLOR
    max_range = FLASK_RANGE

    def __init__(self, stats: StatsSystem, flasks: FlaskRules) -> None:
        self._stats = stats
        self._flasks = flasks

    def facts(
        self, world: World, player: Entity, forecast: DamageForecast
    ) -> tuple[Fact, ...]:
        fire = self._flasks.power(player, TAR_FIRE_POWER)
        return (
            FactText.duration(TAR_TURNS),
            Fact("On fire", f"{fire} a turn for {FactText.turns(TAR_FIRE_TURNS)}", HARM),
            Fact("Area", FactText.square(1)),
        )

    def activate(
        self, world: World, player: Entity, events: list[BaseEvent], tile: Point | None = None
    ) -> int:
        assert tile is not None
        self._flasks.spill_tar(world, player, tile, self.patch(world, player, tile), events)
        world.log("Black tar splashes over the floor.")
        return self._stats.attack_time(player)
