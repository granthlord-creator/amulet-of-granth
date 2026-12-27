"""
Classes or Structs:
    HundredPalmsAbility: Four fast hits on one enemy.

Purpose:
    This module gives a Monk something against a single big enemy.
    Four weaker hits deal far more than a normal one, but Defense counts against each of them.
    Fire, venom and other extras of the gear only work once, or they would be too strong.

Description:
    HundredPalmsAbility accepts any enemy next to the hero.
    CombatSystem resolves the first hit as usual and the others as plain hits.
    All of them together cost the time of a single attack.
"""

from __future__ import annotations

from aog.core.base_event import BaseEvent
from aog.core.types import Point
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.systems.abilities.ability_targeting import AbilityTargeting
from aog.systems.abilities.base_melee_ability import BaseMeleeAbility
from aog.systems.combat_system import CombatSystem
from aog.systems.crafts.constants import PALM_HITS, PALM_POWER
from aog.systems.facts.damage_forecast import DamageForecast
from aog.systems.facts.fact import HARM, Fact
from aog.systems.stats_system import StatsSystem


class HundredPalmsAbility(BaseMeleeAbility):
    key = "hundred_palms"
    display_name = "Hundred Palms"
    summary = "Four fast hits on one enemy."
    cooldown = 12
    description = "Four fast hits on one enemy."
    glyph = "HP"
    icon_color = (240, 184, 144)

    def __init__(self, combat: CombatSystem, stats: StatsSystem) -> None:
        self._combat = combat
        self._stats = stats

    def facts(
        self, world: World, player: Entity, forecast: DamageForecast
    ) -> tuple[Fact, ...]:
        return (Fact("Damage", f"{PALM_HITS} x {forecast.blow(world, player, PALM_POWER)}", HARM),)

    def activate(
        self, world: World, player: Entity, events: list[BaseEvent], tile: Point | None = None
    ) -> int:
        target = AbilityTargeting.adjacent_at(world, player, tile)
        assert target is not None
        world.log(f"Your palms rain down on the {target.name}!")
        for blow in range(PALM_HITS):
            if target.alive:
                self._combat.player_attack(
                    world, player, target, events, multiplier=PALM_POWER, plain=blow > 0
                )
        return self._stats.attack_time(player)
