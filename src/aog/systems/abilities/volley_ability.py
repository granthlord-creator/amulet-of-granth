"""
Classes or Structs:
    VolleyAbility: Lets arrows come down on a small group.

Purpose:
    This module gives the Ranger an answer to a crowd.
    Each enemy in the area takes most of a normal shot.
    It costs one arrow, however many enemies are hit.

Description:
    VolleyAbility asks RangedSystem for a rain instead of a flying missile.
    The arrows fall from above, so enemies in front don't protect those behind them.
    The quick choice is the place that hits the most enemies.
"""

from __future__ import annotations

from aog.core.base_event import BaseEvent
from aog.core.types import Point
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.systems.abilities.base_shot_ability import BaseShotAbility
from aog.systems.facts.damage_forecast import DamageForecast
from aog.systems.facts.fact import Fact
from aog.systems.facts.fact_text import FactText
from aog.systems.ranged.constants import VOLLEY_RADIUS, VOLLEY_SHARE
from aog.systems.ranged.trick_shot import TrickShot
from aog.systems.targeting.target_preview import TargetPreview
from aog.world.blast_area import BlastArea


class VolleyAbility(BaseShotAbility):
    key = "volley"
    display_name = "Volley"
    summary = "Arrows rain on a 3x3 group."
    cooldown = 10
    description = "Arrows rain on a whole group."
    glyph = "VO"
    icon_color = (170, 200, 120)
    trick = TrickShot(key, VOLLEY_SHARE)

    def facts(
        self, world: World, player: Entity, forecast: DamageForecast
    ) -> tuple[Fact, ...]:
        return (
            *super().facts(world, player, forecast),
            Fact("Area", FactText.square(VOLLEY_RADIUS)),
        )

    def preview(self, world: World, player: Entity, tile: Point) -> TargetPreview:
        look = super().preview(world, player, tile)
        if not look.valid:
            return look
        area = BlastArea.square(world.game_map, tile, VOLLEY_RADIUS)
        return TargetPreview(look.path, area, True, color=self.icon_color, note=look.note)

    def auto_tile(self, world: World, player: Entity) -> Point | None:
        foes, best = self._targets(world, player), None
        for foe in foes:
            for tile in BlastArea.square(world.game_map, foe.position.point, VOLLEY_RADIUS):
                look = self.preview(world, player, tile)
                hit = sum(1 for m in foes if m.position.point in look.area)
                rank = (-hit, tile != foe.position.point, tile)
                if look.valid and (best is None or rank < best):
                    best = rank
        return None if best is None else best[2]

    def activate(
        self, world: World, player: Entity, events: list[BaseEvent], tile: Point | None = None
    ) -> int:
        assert tile is not None
        world.log("Your arrows come down like rain!")
        return self._ranged.rain(world, player, tile, events, self.trick)
