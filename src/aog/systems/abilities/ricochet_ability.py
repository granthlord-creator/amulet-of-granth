"""
Classes or Structs:
    RicochetAbility: Shoots an arrow that bounces between enemies.

Purpose:
    This module helps the Ranger against a scattered group.
    The arrow looks for the nearest enemy it has not hit yet, twice.
    It never bounces around corners.

Description:
    RicochetAbility is a normal shot with a trick.
    ShotTricks chooses the next victims when the arrow hits.
    A bounce keeps the distance bonus of the first hit.
"""

from __future__ import annotations

from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.systems.abilities.base_shot_ability import BaseShotAbility
from aog.systems.facts.damage_forecast import DamageForecast
from aog.systems.facts.fact import Fact
from aog.systems.ranged.constants import BOUNCE_SHARE
from aog.systems.ranged.trick_shot import TrickShot


class RicochetAbility(BaseShotAbility):
    key = "ricochet"
    display_name = "Ricochet"
    summary = "A shot that bounces to 2 more."
    cooldown = 8
    description = "The shot bounces to 2 more enemies within 3 tiles."
    glyph = "RI"
    icon_color = (235, 205, 110)
    trick = TrickShot(key)

    def facts(
        self, world: World, player: Entity, forecast: DamageForecast
    ) -> tuple[Fact, ...]:
        return (
            *super().facts(world, player, forecast),
            *self._damage(world, player, forecast, "Bounce", BOUNCE_SHARE),
        )
