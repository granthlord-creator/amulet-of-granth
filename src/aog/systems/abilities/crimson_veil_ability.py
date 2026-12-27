"""
Classes or Structs:
    CrimsonVeilAbility: Spends blood on a shield.

Purpose:
    This module gives the frail Blood Warlock a way to survive a bad moment.
    The shield absorbs far more than it costs, and the price can be won back from the cursed.
    It costs health right away, so it is no help when almost nothing is left.

Description:
    CrimsonVeilAbility raises the same kind of shield as Aegis and Mutagen.
    AbilityRegistry takes the price and writes it into the hero's debt.
    A weaker shield never replaces a stronger one.
"""

from __future__ import annotations

from aog.core.base_event import BaseEvent
from aog.core.types import Point
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.systems.abilities.base_ability import BaseAbility
from aog.systems.crafts.constants import VEIL_TURNS, VEIL_WARD_PCT
from aog.systems.facts.damage_forecast import DamageForecast
from aog.systems.facts.fact import Fact
from aog.systems.facts.fact_text import FactText
from aog.systems.stats_system import StatsSystem
from aog.systems.traits.guard_rules import GuardRules


class CrimsonVeilAbility(BaseAbility):
    key = "crimson_veil"
    display_name = "Crimson Veil"
    summary = "Spend blood on a shield."
    cooldown = 15
    hp_cost_pct = 10
    description = "Turns your blood into a shield."
    glyph = "CV"
    icon_color = (210, 40, 60)

    def __init__(self, stats: StatsSystem) -> None:
        self._stats = stats

    def facts(
        self, world: World, player: Entity, forecast: DamageForecast
    ) -> tuple[Fact, ...]:
        return (
            FactText.shield(self._ward(player)),
            FactText.duration(VEIL_TURNS),
        )

    def _ward(self, player: Entity) -> int:
        return max(1, self._stats.max_hp(player) * VEIL_WARD_PCT // 100)

    def activate(
        self, world: World, player: Entity, events: list[BaseEvent], tile: Point | None = None
    ) -> int:
        GuardRules.raise_ward(player, self._ward(player), VEIL_TURNS, events)
        world.log("Your blood rises around you like a curtain.")
        return self._stats.move_time(player)
