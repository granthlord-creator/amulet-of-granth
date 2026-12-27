"""
Classes or Structs:
    PinningShotAbility: Nails one enemy to the floor.

Purpose:
    This module gives the Ranger time to walk away from a dangerous enemy.
    The enemy keeps its attacks, so it is no help when it already stands next to the hero.
    Shooters and casters go on shooting, because their arms are free.

Description:
    PinningShotAbility is a normal shot with a trick.
    ShotTricks roots the enemy when the arrow hits.
    A boss tears itself free after a single full turn.
"""

from __future__ import annotations

from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.systems.abilities.base_shot_ability import BaseShotAbility
from aog.systems.facts.damage_forecast import DamageForecast
from aog.systems.facts.fact import Fact
from aog.systems.facts.fact_text import FactText
from aog.systems.ranged.constants import PIN_TURNS
from aog.systems.ranged.trick_shot import TrickShot


class PinningShotAbility(BaseShotAbility):
    key = "pinning_shot"
    display_name = "Pinning Shot"
    summary = "Nail an enemy in place."
    cooldown = 12
    description = "Nails the enemy in place. It can still attack what it reaches."
    glyph = "PS"
    icon_color = (200, 170, 110)
    trick = TrickShot(key)

    def facts(
        self, world: World, player: Entity, forecast: DamageForecast
    ) -> tuple[Fact, ...]:
        return (
            *super().facts(world, player, forecast),
            FactText.duration(PIN_TURNS - 1, 1),
        )
