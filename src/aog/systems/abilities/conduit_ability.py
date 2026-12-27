"""
Classes or Structs:
    ConduitAbility: Places a crystal that the hero's next spells come from.

Purpose:
    This module lets the Elementalist attack from a place of their choice.
    Bolts and spells start at the crystal, and Elemental Burst goes off around it as well.
    A new crystal takes the place of the old one.

Description:
    The crystal is a ground zone of one tile and does not block anyone.
    Conduit finds it again when a spell is aimed.
    It needs free floor in sight, up to a few tiles away.
"""

from __future__ import annotations

from aog.core.base_event import BaseEvent
from aog.core.types import Point
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.systems.abilities.ability_targeting import AbilityTargeting
from aog.systems.abilities.base_ground_ability import BaseGroundAbility
from aog.systems.elements.constants import (
    CONDUIT,
    CONDUIT_COLOR,
    CONDUIT_RANGE,
    CONDUIT_TURNS,
)
from aog.systems.facts.damage_forecast import DamageForecast
from aog.systems.facts.fact import Fact
from aog.systems.facts.fact_text import FactText
from aog.systems.stats_system import StatsSystem
from aog.systems.zones.zone_system import ZoneSystem


class ConduitAbility(BaseGroundAbility):
    key = CONDUIT
    magic = True
    display_name = "Conduit"
    summary = "A crystal that casts for you."
    cooldown = 20
    description = (
        "A crystal that casts your Bolt and your spells when it can. Elemental Burst also hits "
        "everyone next to it."
    )
    glyph = "CO"
    icon_color = CONDUIT_COLOR
    max_range = CONDUIT_RANGE

    def __init__(self, stats: StatsSystem, zones: ZoneSystem) -> None:
        self._stats = stats
        self._zones = zones

    def facts(
        self, world: World, player: Entity, forecast: DamageForecast
    ) -> tuple[Fact, ...]:
        return (FactText.duration(CONDUIT_TURNS),)

    def patch(self, world: World, player: Entity, tile: Point) -> tuple[Point, ...]:
        return (tile,)

    def auto_tile(self, world: World, player: Entity) -> Point | None:
        """Behind the nearest enemy, where its friends usually are."""
        target = AbilityTargeting.nearest_visible(world, player, self.max_range - 1)
        if target is None:
            return None
        spot = AbilityTargeting.landing_beside(world, player, target, behind=True)
        valid = spot is not None and self.preview(world, player, spot).valid
        return spot if valid else None

    def activate(
        self, world: World, player: Entity, events: list[BaseEvent], tile: Point | None = None
    ) -> int:
        assert tile is not None
        old = [z for z in world.zones if z.effect_key == CONDUIT and z.owner_eid == player.eid]
        for zone in old:
            world.zones.remove(zone)
        self._zones.create(
            world, player, CONDUIT, (tile,), CONDUIT_TURNS, events, color=CONDUIT_COLOR
        )
        world.log("A crystal grows out of the floor, humming with your magic.")
        return self._stats.move_time(player)
