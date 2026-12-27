"""
Classes or Structs:
    PressurePointAbility: Turns an enemy against its own allies.

Purpose:
    This module lets a Monk fight a crowd with the crowd.
    The struck enemy attacks its nearest ally, and one that stands alone only hits half as hard.
    Against a boss it is a shield for a few turns, because bosses never turn.

Description:
    PressurePointAbility puts the pressured condition on an adjacent enemy without hurting it.
    PressureRules finds the ally, TurnedAi attacks it and FoeStrength halves the damage.
    It costs as much time as a normal attack.
"""

from __future__ import annotations

from aog.core.base_event import BaseEvent
from aog.core.types import Point
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.events.status_applied_event import StatusAppliedEvent
from aog.systems.abilities.ability_targeting import AbilityTargeting
from aog.systems.abilities.base_melee_ability import BaseMeleeAbility
from aog.systems.crafts.constants import PRESSURE_TURNS, PRESSURED
from aog.systems.facts.damage_forecast import DamageForecast
from aog.systems.facts.fact import Fact
from aog.systems.facts.fact_text import FactText
from aog.systems.stats_system import StatsSystem


class PressurePointAbility(BaseMeleeAbility):
    key = "pressure_point"
    display_name = "Pressure Point"
    summary = "An enemy attacks its own allies."
    cooldown = 15
    description = (
        "The enemy attacks its nearest ally. Bosses and lone enemies hurt you half as much "
        "instead."
    )
    glyph = "PP"
    icon_color = (230, 90, 70)

    def __init__(self, stats: StatsSystem) -> None:
        self._stats = stats

    def facts(
        self, world: World, player: Entity, forecast: DamageForecast
    ) -> tuple[Fact, ...]:
        return (FactText.duration(PRESSURE_TURNS),)

    def activate(
        self, world: World, player: Entity, events: list[BaseEvent], tile: Point | None = None
    ) -> int:
        target = AbilityTargeting.adjacent_at(world, player, tile)
        assert target is not None and target.monster is not None
        target.status.buffs[PRESSURED] = PRESSURE_TURNS
        target.monster.brain.interrupt()
        target.awareness.notice(player.position.point)
        events.append(StatusAppliedEvent(target.eid, PRESSURED, PRESSURE_TURNS))
        world.log(f"You strike a pressure point of the {target.name}.")
        return self._stats.attack_time(player)
