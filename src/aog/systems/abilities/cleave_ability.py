"""
Classes or Structs:
    CleaveAbility: Hits every adjacent enemy with a stronger swing.

Purpose:
    This module gives the player a way to fight crowds.
    Cleave hits all eight neighbours for a quarter more damage than a normal blow.
    Its five-turn cooldown keeps it a tactical choice.

Description:
    CleaveAbility implements BaseAbility using the injected CombatSystem for each hit.
    It takes as long as a normal attack, using the StatsSystem's attack time.
    A CleaveSwungEvent drives the ring of sparks even when nothing is hit.
"""

from __future__ import annotations

from aog.core.base_event import BaseEvent
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.events.cleave_swung_event import CleaveSwungEvent
from aog.systems.abilities.base_ability import BaseAbility
from aog.systems.combat_system import CombatSystem
from aog.systems.stats_system import StatsSystem

CLEAVE_MULTIPLIER = 1.25


class CleaveAbility(BaseAbility):
    key = "cleave"
    display_name = "Cleave"
    cooldown = 5
    description = "Cleave: hit every adjacent enemy"
    glyph = "CL"

    def __init__(self, combat: CombatSystem, stats: StatsSystem) -> None:
        self._combat = combat
        self._stats = stats

    def activate(self, world: World, player: Entity, events: list[BaseEvent]) -> int:
        events.append(CleaveSwungEvent(player.eid))
        targets = [m for m in world.monsters() if m.position.distance_to(player.position) == 1]
        for monster in targets:
            self._combat.player_attack(world, player, monster, events, multiplier=CLEAVE_MULTIPLIER)
        if not targets:
            world.log("You cleave the empty air.")
        return self._stats.attack_time(player)
