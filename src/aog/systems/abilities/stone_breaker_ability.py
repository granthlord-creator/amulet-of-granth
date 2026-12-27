"""
Classes or Structs:
    StoneBreakerAbility: A hit that ruins armour and weakens the arms behind it.

Purpose:
    This module helps a Monk against knights, Trolls and bosses.
    Their armour counts for half afterwards, and everything they do hurts less.
    Many small hits profit most, because Defense weighs on each of them.

Description:
    StoneBreakerAbility lands a normal hit and then adds two conditions.
    The sundered condition halves the Defense that StatsSystem reports for a monster.
    FoeStrength reads the numbed condition for blows, arrows and spells.
"""

from __future__ import annotations

from aog.core.base_event import BaseEvent
from aog.core.types import Point
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.events.status_applied_event import StatusAppliedEvent
from aog.systems.abilities.ability_targeting import AbilityTargeting
from aog.systems.abilities.base_melee_ability import BaseMeleeAbility
from aog.systems.combat_system import CombatSystem
from aog.systems.crafts.constants import NUMBED, STONE_BREAK_TURNS, SUNDERED
from aog.systems.facts.damage_forecast import DamageForecast
from aog.systems.facts.fact import HARM, Fact
from aog.systems.facts.fact_text import FactText
from aog.systems.stats_system import StatsSystem


class StoneBreakerAbility(BaseMeleeAbility):
    key = "stone_breaker"
    display_name = "Stone Breaker"
    summary = "Ruin armour and weaken an enemy."
    cooldown = 12
    description = "Halves the Defense of an enemy and makes it deal 25% less damage."
    glyph = "ST"
    icon_color = (190, 200, 225)

    def __init__(self, combat: CombatSystem, stats: StatsSystem) -> None:
        self._combat = combat
        self._stats = stats

    def facts(
        self, world: World, player: Entity, forecast: DamageForecast
    ) -> tuple[Fact, ...]:
        return (
            Fact("Damage", forecast.blow(world, player), HARM),
            FactText.duration(STONE_BREAK_TURNS),
        )

    def activate(
        self, world: World, player: Entity, events: list[BaseEvent], tile: Point | None = None
    ) -> int:
        target = AbilityTargeting.adjacent_at(world, player, tile)
        assert target is not None
        world.log(f"You strike the {target.name} like a hammer!")
        self._combat.player_attack(world, player, target, events)
        if target.alive:
            buffs = target.status.buffs
            for key in (SUNDERED, NUMBED):
                buffs[key] = max(buffs.get(key, 0), STONE_BREAK_TURNS)
            events.append(StatusAppliedEvent(target.eid, SUNDERED, STONE_BREAK_TURNS))
        return self._stats.attack_time(player)
