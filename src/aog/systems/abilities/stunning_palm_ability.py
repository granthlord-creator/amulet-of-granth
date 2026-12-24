"""
Classes or Structs:
    StunningPalmAbility: Monk ability that strikes an adjacent enemy and stuns it.

Purpose:
    This module gives the monk control over a single dangerous enemy.
    A stunned monster loses two turns' worth of time and falls behind.
    It is the monk's answer to slow, heavy hitters like the Hunter.

Description:
    StunningPalmAbility implements the BaseAbility Strategy using CombatSystem for the blow.
    The stun drains the target's energy by two of its own move times.
    The strongest adjacent enemy is chosen, since that is the one worth stopping.
"""

from __future__ import annotations

from aog.core.base_event import BaseEvent
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.events.status_applied_event import StatusAppliedEvent
from aog.systems.abilities.ability_targeting import AbilityTargeting
from aog.systems.abilities.base_ability import BaseAbility
from aog.systems.champions.champion_rules import ChampionRules
from aog.systems.combat_system import CombatSystem
from aog.systems.stats_system import StatsSystem

STUN_TURNS = 2


class StunningPalmAbility(BaseAbility):
    key = "stunning_palm"
    display_name = "Stunning Palm"
    cooldown = 10
    description = "Stunning Palm: strike and stun the strongest adjacent enemy for 2 turns"
    glyph = "SP"
    icon_color = (255, 240, 160)

    def __init__(self, combat: CombatSystem, stats: StatsSystem) -> None:
        self._combat = combat
        self._stats = stats

    def unavailable(self, world: World, player: Entity) -> str | None:
        return None if AbilityTargeting.adjacent(world, player) else "No enemy in reach"

    def activate(self, world: World, player: Entity, events: list[BaseEvent]) -> int:
        foes = AbilityTargeting.adjacent(world, player)
        target = max(foes, key=lambda m: (m.combat.base_attack, -m.eid))
        self._combat.player_attack(world, player, target, events)
        if target.alive:
            turns = ChampionRules.control(target, STUN_TURNS)
            target.energy.energy -= self._stats.move_time(target) * turns
            if target.monster is not None:
                target.monster.brain.interrupt()
            events.append(StatusAppliedEvent(target.eid, "stunned", turns))
            world.log(f"The {target.name} is stunned!")
        return self._stats.attack_time(player)
