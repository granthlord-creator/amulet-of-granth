"""
Classes or Structs:
    SmokeBombAbility: Throws a cloud in which enemies lose track of the hero.

Purpose:
    This module gives the Rogue a way out of a fight that is already going on.
    Whoever stands in the smoke, or can't see through it, forgets where the Rogue is.
    Bosses are fooled as well, but a second backstab hurts them less.

Description:
    The cloud is ordinary fog, which FovSystem treats as opaque and StealthSystem respects.
    Enemies forget after the field of view was worked out again with the new cloud.
    An Echo only clears the heads of those inside, because the hero may still be in plain sight.
"""

from __future__ import annotations

from aog.core.base_event import BaseEvent
from aog.core.types import Point
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.events.fog_released_event import FogReleasedEvent
from aog.systems.abilities.base_ground_ability import BaseGroundAbility
from aog.systems.crafts.constants import SMOKE_TURNS, TOSS_RANGE
from aog.systems.facts.damage_forecast import DamageForecast
from aog.systems.facts.fact import Fact
from aog.systems.facts.fact_text import FactText
from aog.systems.fov_system import FovSystem
from aog.systems.stats_system import StatsSystem


class SmokeBombAbility(BaseGroundAbility):
    key = "smoke_bomb"
    display_name = "Smoke Bomb"
    summary = "Make enemies lose track of you."
    cooldown = 20
    description = (
        "Enemies in the cloud or behind it lose track of you. You can throw it at your own feet."
    )
    glyph = "SM"
    icon_color = (170, 170, 185)
    max_range = TOSS_RANGE

    def __init__(self, stats: StatsSystem, fov: FovSystem) -> None:
        self._stats = stats
        self._fov = fov

    def facts(
        self, world: World, player: Entity, forecast: DamageForecast
    ) -> tuple[Fact, ...]:
        return (
            FactText.duration(SMOKE_TURNS),
            Fact("Area", FactText.square(1)),
        )

    def auto_tile(self, world: World, player: Entity) -> Point | None:
        return player.position.point

    def activate(
        self, world: World, player: Entity, events: list[BaseEvent], tile: Point | None = None
    ) -> int:
        assert tile is not None
        cloud = self.patch(world, player, tile)
        for point in cloud:
            world.fog.add(point, max(SMOKE_TURNS, world.fog.tiles.get(point, 0)))
        self._fov.update(world)
        events.append(FogReleasedEvent(player.eid, tile))
        world.log("Thick smoke bursts out of your bomb!")
        for monster in world.monsters():
            here = monster.position.point
            blind = not player.is_echo and not world.is_visible(*here)
            if monster.awareness.aware and (here in cloud or blind):
                assert monster.monster is not None
                monster.awareness.forget()
                monster.monster.brain.interrupt()
        return self._stats.move_time(player)
