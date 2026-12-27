"""
Classes or Structs:
    AcidFlaskAbility: Throws a flask of acid.

Purpose:
    This module helps the Alchemist against armoured enemies.
    The acid burns whoever stands in it and halves their Defense.
    Fighters profit from the broken armour, and bombers from the damage.

Description:
    AcidFlaskAbility covers the 3x3 tiles around the chosen one, up to the walls.
    FlaskRules lays the pool as a ground zone.
    AcidPoolEffect hurts the enemies in it each turn.
"""

from __future__ import annotations

from aog.core.base_event import BaseEvent
from aog.core.types import Point
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.systems.abilities.base_ground_ability import BaseGroundAbility
from aog.systems.crafts.constants import ACID, ACID_COLOR, ACID_POWER, ACID_TURNS, FLASK_RANGE
from aog.systems.crafts.flask_rules import FlaskRules
from aog.systems.facts.damage_forecast import DamageForecast
from aog.systems.facts.fact import HARM, Fact
from aog.systems.facts.fact_text import FactText
from aog.systems.stats_system import StatsSystem


class AcidFlaskAbility(BaseGroundAbility):
    key = ACID
    magic = True
    display_name = "Acid Flask"
    summary = "A pool that burns and melts armour."
    cooldown = 15
    description = "The acid burns enemies and halves their Defense."
    glyph = "AF"
    icon_color = ACID_COLOR
    max_range = FLASK_RANGE

    def __init__(self, stats: StatsSystem, flasks: FlaskRules) -> None:
        self._stats = stats
        self._flasks = flasks

    def facts(
        self, world: World, player: Entity, forecast: DamageForecast
    ) -> tuple[Fact, ...]:
        return (
            Fact("Damage", f"{self._flasks.power(player, ACID_POWER)} a turn", HARM),
            FactText.duration(ACID_TURNS),
            Fact("Area", FactText.square(1)),
        )

    def activate(
        self, world: World, player: Entity, events: list[BaseEvent], tile: Point | None = None
    ) -> int:
        assert tile is not None
        self._flasks.spill_acid(world, player, tile, self.patch(world, player, tile), events)
        world.log("The flask bursts, and acid hisses over the floor.")
        return self._stats.attack_time(player)
