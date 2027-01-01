"""
Classes or Structs:
    LeaveLightAbility: Aldren's second gift, a candle that draws enemies like moths.

Purpose:
    This module moves enemies that haven't noticed the hero.
    A candle in a corner clears a corridor without a fight.
    Somebody who is already fighting doesn't care about candles.

Description:
    LeaveLightAbility puts a zone of one tile on the floor.
    CandleLure walks everybody in reach towards it.
    Sleepers stay asleep and bosses ignore it.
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
from aog.systems.faith import constants as c
from aog.systems.stats_system import StatsSystem
from aog.systems.zones.zone_system import ZoneSystem


class LeaveLightAbility(BaseGroundAbility):
    key = c.CANDLE
    display_name = "Leave a Light"
    summary = "A candle draws enemies."
    cooldown = 25
    description = (
        "Enemies that aren't fighting you walk to the candle. Sleepers and bosses don't."
    )
    glyph = "LL"
    icon_color = (255, 215, 90)
    max_range = c.CANDLE_RANGE

    def __init__(self, stats: StatsSystem, zones: ZoneSystem) -> None:
        self._stats = stats
        self._zones = zones

    def facts(
        self, world: World, player: Entity, forecast: DamageForecast
    ) -> tuple[Fact, ...]:
        return (
            FactText.duration(c.CANDLE_TURNS),
            Fact("Seen from", FactText.tiles(c.CANDLE_LURE)),
        )

    def patch(self, world: World, player: Entity, tile: Point) -> tuple[Point, ...]:
        return (tile,)

    def activate(
        self, world: World, player: Entity, events: list[BaseEvent], tile: Point | None = None
    ) -> int:
        assert tile is not None
        self._zones.create(
            world,
            player,
            c.CANDLE,
            (tile,),
            c.CANDLE_TURNS,
            events,
            color=self.icon_color,
            data={"x": tile[0], "y": tile[1]},
        )
        world.log("You leave a candle behind. Somebody might be cold.")
        return self._stats.move_time(player)
