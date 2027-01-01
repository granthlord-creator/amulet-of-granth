"""
Classes or Structs:
    SetAnvilAbility: Gorrum's first gift, an anvil that lands on a free tile.

Purpose:
    This module lets the hero close a gap or catch an enemy between two hard things.
    An anvil stops feet, arrows and spells for a few turns.
    It helps every class, because walls help everybody.

Description:
    SetAnvilAbility is a ground ability that creates a zone of one tile.
    Anvil then closes that tile on the map and raises the damage against whoever is caught.
    Stairs and people are refused in the preview.
"""

from __future__ import annotations

from aog.core.base_event import BaseEvent
from aog.core.types import Point
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.systems.abilities.ability_targeting import AbilityTargeting
from aog.systems.abilities.base_ground_ability import BaseGroundAbility
from aog.systems.facts.damage_forecast import DamageForecast
from aog.systems.facts.fact import Fact
from aog.systems.facts.fact_text import FactText
from aog.systems.faith import constants as c
from aog.systems.faith.anvil import Anvil
from aog.systems.stats_system import StatsSystem
from aog.systems.targeting.target_preview import TargetPreview
from aog.systems.zones.zone_system import ZoneSystem


class SetAnvilAbility(BaseGroundAbility):
    key = c.ANVIL
    display_name = "Set the Anvil"
    summary = "An anvil blocks a tile."
    cooldown = 25
    description = (
        "An anvil lands on a free tile and blocks the way and all shots. "
        "An enemy between you and it takes 50% more damage from you."
    )
    glyph = "AN"
    icon_color = (196, 176, 150)
    max_range = c.ANVIL_RANGE

    def __init__(self, stats: StatsSystem, zones: ZoneSystem) -> None:
        self._stats = stats
        self._zones = zones

    def facts(
        self, world: World, player: Entity, forecast: DamageForecast
    ) -> tuple[Fact, ...]:
        return (FactText.duration(c.ANVIL_TURNS), Fact("Caught enemy", f"+{c.ANVIL_PCT}% damage"))

    def patch(self, world: World, player: Entity, tile: Point) -> tuple[Point, ...]:
        return (tile,)

    def preview(self, world: World, player: Entity, tile: Point) -> TargetPreview:
        if world.game_map.in_bounds(*tile) and world.blocker_at(*tile) is not None:
            return TargetPreview(reason="Somebody stands there")
        if world.game_map.in_bounds(*tile) and world.game_map.is_stairs(*tile):
            return TargetPreview(reason="Not on the stairs")
        return super().preview(world, player, tile)

    def auto_tile(self, world: World, player: Entity) -> Point | None:
        """Right behind the nearest enemy, where it hurts most."""
        target = AbilityTargeting.nearest_visible(world, player, self.max_range - 1)
        if target is None:
            return None
        spot = AbilityTargeting.landing_beside(world, player, target, behind=True)
        return spot if spot is not None and self.preview(world, player, spot).valid else None

    def activate(
        self, world: World, player: Entity, events: list[BaseEvent], tile: Point | None = None
    ) -> int:
        assert tile is not None
        self._zones.create(
            world,
            player,
            c.ANVIL,
            (tile,),
            c.ANVIL_TURNS,
            events,
            color=self.icon_color,
            data={"x": tile[0], "y": tile[1]},
        )
        Anvil.settle(world)
        world.log("An anvil lands with a crash. Gorrum wants it back.")
        return self._stats.move_time(player)
