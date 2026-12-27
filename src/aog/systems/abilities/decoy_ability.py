"""
Classes or Structs:
    DecoyAbility: Leaves a straw dummy that enemies attack.

Purpose:
    This module buys the Rogue a few turns to run, or to stab whoever is busy.
    Every enemy in the fight that sees the dummy goes for it until it falls apart.
    Those that haven't noticed the Rogue yet take no interest in it.

Description:
    DecoyAbility lays a ground zone on one free tile next to the hero.
    The Decoy rules decide who is fooled, and DecoyedAi plays out what they do.
    The quick key picks the free tile that is closest to the nearest enemy.
"""

from __future__ import annotations

from aog.core.base_event import BaseEvent
from aog.core.types import Point
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.systems.abilities.ability_targeting import AbilityTargeting
from aog.systems.abilities.base_targeted_ability import BaseTargetedAbility
from aog.systems.constants import SIGHT_RADIUS
from aog.systems.crafts.constants import DECOY, DECOY_BOSS_TURNS, DECOY_COLOR, DECOY_TURNS
from aog.systems.facts.damage_forecast import DamageForecast
from aog.systems.facts.fact import Fact
from aog.systems.facts.fact_text import FactText
from aog.systems.stats_system import StatsSystem
from aog.systems.targeting.target_preview import TargetPreview
from aog.systems.zones.zone_system import ZoneSystem
from aog.world.blast_area import BlastArea


class DecoyAbility(BaseTargetedAbility):
    key = DECOY
    display_name = "Decoy"
    summary = "A dummy that enemies attack."
    cooldown = 20
    description = "Puts a dummy next to you, and the enemies fighting you attack it instead."
    glyph = "DC"
    icon_color = DECOY_COLOR
    max_range = 1

    def __init__(self, stats: StatsSystem, zones: ZoneSystem) -> None:
        self._stats = stats
        self._zones = zones

    def facts(
        self, world: World, player: Entity, forecast: DamageForecast
    ) -> tuple[Fact, ...]:
        return (FactText.duration(DECOY_TURNS, DECOY_BOSS_TURNS),)

    def unavailable(self, world: World, player: Entity) -> str | None:
        return None if self._free(world, player) else "No room for it"

    @staticmethod
    def _free(world: World, player: Entity) -> list[Point]:
        around = BlastArea.square(world.game_map, player.position.point, 1)
        return [tile for tile in around if AbilityTargeting.is_free(world, tile)]

    def auto_tile(self, world: World, player: Entity) -> Point | None:
        free = self._free(world, player)
        foe = AbilityTargeting.nearest_visible(world, player, SIGHT_RADIUS)
        if foe is None or not free:
            return next(iter(free), None)
        fx, fy = foe.position.point
        return min(free, key=lambda t: ((t[0] - fx) ** 2 + (t[1] - fy) ** 2, t))

    def preview(self, world: World, player: Entity, tile: Point) -> TargetPreview:
        if tile not in self._free(world, player):
            return TargetPreview(reason="Choose a free tile next to you")
        return TargetPreview(area=(tile,), valid=True, color=self.icon_color)

    def activate(
        self, world: World, player: Entity, events: list[BaseEvent], tile: Point | None = None
    ) -> int:
        assert tile is not None
        self._zones.create(
            world, player, DECOY, (tile,), DECOY_TURNS, events, color=DECOY_COLOR
        )
        world.log("You prop up a dummy beside you.")
        return self._stats.move_time(player)
