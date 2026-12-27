"""
Classes or Structs:
    RendAbility: Tears a wound that keeps bleeding with the hero's Fury.

Purpose:
    This module lets the Berserker hurt an enemy while fighting or chasing others.
    The first cut is weak, but the bleeding adds up to more than a normal hit.
    It keeps the Fury of the moment it was struck, so healing afterwards costs nothing.

Description:
    RendAbility strikes through CombatSystem and then starts damage over time.
    The strength of the bleeding is worked out before the blow, from the same boosts.
    AfflictionSystem ticks it once a turn, and Defense doesn't lower it.
"""

from __future__ import annotations

from aog.core.base_event import BaseEvent
from aog.core.types import Point
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.systems.abilities.ability_targeting import AbilityTargeting
from aog.systems.abilities.base_melee_ability import BaseMeleeAbility
from aog.systems.combat_system import CombatSystem
from aog.systems.crafts.constants import REND, REND_BLEED_PCT, REND_POWER, REND_TURNS
from aog.systems.echo.echo_rules import EchoRules
from aog.systems.facts.damage_forecast import DamageForecast
from aog.systems.facts.fact import HARM, Fact
from aog.systems.facts.fact_text import FactText
from aog.systems.stats_system import StatsSystem


class RendAbility(BaseMeleeAbility):
    key = REND
    display_name = "Rend"
    summary = "A deep wound that grows with your Fury."
    cooldown = 12
    description = "Tears a wound that bleeds. It keeps the Fury you have now."
    glyph = "RE"
    icon_color = (215, 50, 60)

    def __init__(self, combat: CombatSystem, stats: StatsSystem) -> None:
        self._combat = combat
        self._stats = stats

    def facts(
        self, world: World, player: Entity, forecast: DamageForecast
    ) -> tuple[Fact, ...]:
        boost = forecast.boost(world, player, weapon=True)
        return (
            Fact("Damage", forecast.blow(world, player, REND_POWER), HARM),
            FactText.lingering("Bleed", self._wound(player, boost), REND_TURNS),
        )

    def activate(
        self, world: World, player: Entity, events: list[BaseEvent], tile: Point | None = None
    ) -> int:
        target = AbilityTargeting.adjacent_at(world, player, tile)
        assert target is not None
        bleeding = self.bleeding(world, player, target)
        self._combat.player_attack(world, player, target, events, multiplier=REND_POWER)
        if target.alive:
            old = target.status.dots.get(REND, [0, 0])
            target.status.dots[REND] = [max(old[0], bleeding), REND_TURNS]
            world.log(f"You tear the {target.name} open!")
        return self._stats.attack_time(player)

    def bleeding(self, world: World, player: Entity, target: Entity) -> int:
        """Health lost each turn: a share of a normal hit before Defense."""
        stats = self._stats.derive(player)
        boost = self._combat.outgoing.boost(world, player, target, stats, weapon=True)
        return self._wound(player, boost.factor)

    def _wound(self, player: Entity, factor: float) -> int:
        stats = self._stats.derive(player)
        hit = (stats.phys_min + stats.phys_max) / 2 * factor
        return EchoRules.dealt(player, max(1, round(hit * REND_BLEED_PCT / 100)))
