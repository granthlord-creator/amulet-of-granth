"""
Classes or Structs:
    ThicketAbility: Veshka's second gift, a hedge full of thorns.

Purpose:
    This module grows a hedge across a corridor.
    Whoever pushes through is hurt and bleeds, and that includes the hero.
    Arrows fly over it, so it is no wall.

Description:
    ThicketAbility creates one zone per tile, so that each piece is drawn on its own.
    Thicket hurts everybody who steps into one of them.
    The row stands across the line between the hero and the chosen tile.
"""

from __future__ import annotations

from aog.core.base_event import BaseEvent
from aog.core.types import Point
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.systems.abilities.base_ground_ability import BaseGroundAbility
from aog.systems.echo.echo_rules import EchoRules
from aog.systems.facts.damage_forecast import DamageForecast
from aog.systems.facts.fact import HARM, Fact
from aog.systems.facts.fact_text import FactText
from aog.systems.faith import constants as c
from aog.systems.stats_system import StatsSystem
from aog.systems.zones.zone_system import ZoneSystem


class ThicketAbility(BaseGroundAbility):
    key = c.THICKET
    display_name = "Thicket"
    summary = "A hedge that cuts."
    cooldown = 25
    description = (
        "A hedge 5 tiles wide. Whoever pushes through is hurt and bleeds, you too."
    )
    glyph = "TH"
    icon_color = (90, 180, 80)
    max_range = c.THICKET_RANGE

    def __init__(self, stats: StatsSystem, zones: ZoneSystem) -> None:
        self._stats = stats
        self._zones = zones

    def facts(
        self, world: World, player: Entity, forecast: DamageForecast
    ) -> tuple[Fact, ...]:
        return (
            Fact("Damage", f"{self.power(player)} a step", HARM),
            FactText.duration(c.THICKET_TURNS),
        )

    def power(self, player: Entity) -> int:
        """A part of the hero's average hit, before the Defense of whoever walks in."""
        normal = self._stats.derive(player).phys_min + 1
        return max(1, EchoRules.dealt(player, normal * c.THICKET_POWER // 100))

    def patch(self, world: World, player: Entity, tile: Point) -> tuple[Point, ...]:
        (x, y), (px, py) = tile, player.position.point
        across = (0, 1) if abs(x - px) >= abs(y - py) else (1, 0)
        game_map, row = world.game_map, [tile]
        for way in (1, -1):
            for step in range(1, c.THICKET_REACH + 1):
                spot = (x + across[0] * step * way, y + across[1] * step * way)
                if not game_map.in_bounds(*spot) or not game_map.walkable[spot]:
                    break
                row.append(spot)
        return tuple(sorted(row))

    def activate(
        self, world: World, player: Entity, events: list[BaseEvent], tile: Point | None = None
    ) -> int:
        assert tile is not None
        for x, y in self.patch(world, player, tile):
            self._zones.create(
                world,
                player,
                c.THICKET,
                ((x, y),),
                c.THICKET_TURNS,
                events,
                power=self.power(player),
                color=self.icon_color,
                data={"x": x, "y": y},
            )
        world.log("Thorns push up through the stone. Veshka calls it a garden.")
        return self._stats.move_time(player)
