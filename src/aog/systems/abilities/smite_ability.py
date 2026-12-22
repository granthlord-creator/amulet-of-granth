"""
Classes or Structs:
    SmiteAbility: Paladin ability that strikes an adjacent enemy with holy force.

Purpose:
    This module is the paladin's main weapon against the dead and the ash cult.
    A smite is a heavier blow followed by holy damage that triples against those foes.
    A broken oath takes Smite away until the next new floor.

Description:
    SmiteAbility implements the BaseAbility Strategy using CombatSystem for both hits.
    It prefers adjacent undead or cultists, then the weakest adjacent enemy.
    Holy damage grows with Intelligence and goes through spell_hit so hexes and banes apply.
"""

from __future__ import annotations

from aog.core.base_event import BaseEvent
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.events.status_applied_event import StatusAppliedEvent
from aog.systems.abilities.ability_targeting import AbilityTargeting
from aog.systems.abilities.base_ability import BaseAbility
from aog.systems.combat_system import CombatSystem
from aog.systems.constants import BUFFS
from aog.systems.stats_system import StatsSystem
from aog.systems.traits.consumable_rules import OATH_COUNTER

SMITE_MULTIPLIER = 1.5
HOLY_BASE = 4
HOLY_FOE_MULTIPLIER = 3


class SmiteAbility(BaseAbility):
    key = "smite"
    display_name = "Smite"
    cooldown = 6
    description = "Smite: a heavy holy blow, then take 25% less damage for 3 turns"
    glyph = "SM"
    icon_color = (255, 230, 140)

    def __init__(self, combat: CombatSystem, stats: StatsSystem) -> None:
        self._combat = combat
        self._stats = stats

    def _target(self, world: World, player: Entity) -> Entity | None:
        foes = AbilityTargeting.adjacent(world, player)
        if not foes:
            return None
        holy = self._combat.outgoing.is_holy_target
        return min(foes, key=lambda m: (not holy(m), m.health.hp, m.eid))

    def unavailable(self, world: World, player: Entity) -> str | None:
        if world.floor_counters.get(OATH_COUNTER):
            return "Your oath is broken"
        return None if self._target(world, player) else "No enemy in reach"

    def activate(self, world: World, player: Entity, events: list[BaseEvent]) -> int:
        target = self._target(world, player)
        assert target is not None
        world.log("You smite with holy wrath!")
        self._combat.player_attack(world, player, target, events, multiplier=SMITE_MULTIPLIER)
        if target.alive:
            holy = self._stats.ability_damage(player, HOLY_BASE)
            if self._combat.outgoing.is_holy_target(target):
                holy *= HOLY_FOE_MULTIPLIER
            dealt = self._combat.spell_hit(world, player, target, holy, events)
            world.log(f"Holy light sears the {target.name} for {dealt}.")
        turns = BUFFS["holy_guard"].turns
        player.status.buffs["holy_guard"] = turns
        events.append(StatusAppliedEvent(player.eid, "holy_guard", turns))
        return self._stats.attack_time(player)
