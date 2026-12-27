"""
Classes or Structs:
    MutagenAbility: Turns the Alchemist into a brute for a few turns.

Purpose:
    This module opens the melee path of the Alchemist.
    Their Intelligence makes melee hits much harder, and a shield covers their frail body.
    It is a power for one fight, so it takes long to recharge.

Description:
    MutagenAbility sets the mutagen buff and gives a ward worth a share of maximum health.
    MutagenRules turns the buff into damage whenever the hero strikes in melee.
    Drinking it takes as long as a step.
"""

from __future__ import annotations

from aog.core.base_event import BaseEvent
from aog.core.types import Point
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.events.status_applied_event import StatusAppliedEvent
from aog.systems.abilities.base_ability import BaseAbility
from aog.systems.crafts.constants import (
    MUTAGEN,
    MUTAGEN_PCT_PER_INT,
    MUTAGEN_TURNS,
    MUTAGEN_WARD_PCT,
)
from aog.systems.facts.damage_forecast import DamageForecast
from aog.systems.facts.fact import HARM, Fact
from aog.systems.facts.fact_text import FactText
from aog.systems.stats_system import StatsSystem
from aog.systems.traits.guard_rules import GuardRules


class MutagenAbility(BaseAbility):
    key = MUTAGEN
    display_name = "Mutagen"
    summary = "Intelligence makes you hit harder."
    cooldown = 25
    description = "Your Intelligence makes your melee hits harder, and a shield covers you."
    glyph = "MU"
    icon_color = (120, 200, 110)

    def __init__(self, stats: StatsSystem) -> None:
        self._stats = stats

    def facts(
        self, world: World, player: Entity, forecast: DamageForecast
    ) -> tuple[Fact, ...]:
        bonus = MUTAGEN_PCT_PER_INT * self._stats.derive(player).intelligence
        return (
            Fact("Melee damage", f"+{bonus}%", HARM),
            FactText.shield(self._ward(player)),
            FactText.duration(MUTAGEN_TURNS),
        )

    def _ward(self, player: Entity) -> int:
        return max(1, self._stats.max_hp(player) * MUTAGEN_WARD_PCT // 100)

    def activate(
        self, world: World, player: Entity, events: list[BaseEvent], tile: Point | None = None
    ) -> int:
        player.status.buffs[MUTAGEN] = MUTAGEN_TURNS
        events.append(StatusAppliedEvent(player.eid, MUTAGEN, MUTAGEN_TURNS))
        GuardRules.raise_ward(player, self._ward(player), MUTAGEN_TURNS, events)
        world.log("Your muscles swell and your skin turns green!")
        return self._stats.move_time(player)
