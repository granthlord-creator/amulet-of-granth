"""
Classes or Structs:
    SkullsplitterAbility: One heavy blow that goes straight through armour.

Purpose:
    This module gives the Berserker an answer to a single big enemy.
    Bosses and armoured knights lose the protection that usually makes them slow to kill.
    Fury multiplies the blow, so it pays to wait until the fight has hurt a little.

Description:
    SkullsplitterAbility accepts any enemy next to the hero.
    CombatSystem resolves the blow with a multiplier and without the target's Defense.
    It costs as much time as a normal attack with the weapon in hand.
"""

from __future__ import annotations

from aog.core.base_event import BaseEvent
from aog.core.types import Point
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.systems.abilities.ability_targeting import AbilityTargeting
from aog.systems.abilities.base_melee_ability import BaseMeleeAbility
from aog.systems.combat_system import CombatSystem
from aog.systems.crafts.constants import SPLIT_POWER
from aog.systems.facts.damage_forecast import DamageForecast
from aog.systems.facts.fact import HARM, Fact
from aog.systems.stats_system import StatsSystem


class SkullsplitterAbility(BaseMeleeAbility):
    key = "skullsplitter"
    display_name = "Skullsplitter"
    summary = "A heavy hit that ignores Defense."
    cooldown = 10
    description = "A heavy hit that ignores Defense."
    glyph = "SK"
    icon_color = (230, 90, 70)

    def __init__(self, combat: CombatSystem, stats: StatsSystem) -> None:
        self._combat = combat
        self._stats = stats

    def facts(
        self, world: World, player: Entity, forecast: DamageForecast
    ) -> tuple[Fact, ...]:
        return (Fact("Damage", forecast.blow(world, player, SPLIT_POWER), HARM),)

    def activate(
        self, world: World, player: Entity, events: list[BaseEvent], tile: Point | None = None
    ) -> int:
        target = AbilityTargeting.adjacent_at(world, player, tile)
        assert target is not None
        world.log(f"You bring your weapon down on the {target.name}!")
        self._combat.player_attack(
            world, player, target, events, multiplier=SPLIT_POWER, pierce=True
        )
        return self._stats.attack_time(player)
