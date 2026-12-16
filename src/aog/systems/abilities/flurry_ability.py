"""
Classes or Structs:
    FlurryAbility: Monk ability that lands three quick blows on adjacent enemies.

Purpose:
    This module gives the monk a burst of damage in close combat.
    Three lighter blows can finish a wounded enemy and then move on to the next.
    Each blow is a real attack, so crits, procs and lifesteal all apply.

Description:
    FlurryAbility implements the BaseAbility Strategy using CombatSystem for each blow.
    Each blow picks the weakest living adjacent enemy, so kills roll over to the next foe.
    It takes the time of a single attack from the injected StatsSystem.
"""

from __future__ import annotations

from aog.core.base_event import BaseEvent
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.systems.abilities.ability_targeting import AbilityTargeting
from aog.systems.abilities.base_ability import BaseAbility
from aog.systems.combat_system import CombatSystem
from aog.systems.stats_system import StatsSystem

FLURRY_BLOWS = 3
FLURRY_MULTIPLIER = 0.6


class FlurryAbility(BaseAbility):
    key = "flurry"
    display_name = "Flurry"
    cooldown = 6
    description = "Flurry: three quick blows at 60% damage"
    glyph = "FL"
    icon_color = (250, 180, 80)

    def __init__(self, combat: CombatSystem, stats: StatsSystem) -> None:
        self._combat = combat
        self._stats = stats

    def unavailable(self, world: World, player: Entity) -> str | None:
        return None if AbilityTargeting.adjacent(world, player) else "No enemy in reach"

    def activate(self, world: World, player: Entity, events: list[BaseEvent]) -> int:
        for _ in range(FLURRY_BLOWS):
            foes = AbilityTargeting.adjacent(world, player)
            if not foes or not player.alive:
                break
            target = min(foes, key=lambda m: (m.health.hp, m.eid))
            self._combat.player_attack(world, player, target, events, FLURRY_MULTIPLIER)
        return self._stats.attack_time(player)
