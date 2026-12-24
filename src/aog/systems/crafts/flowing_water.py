"""
Classes or Structs:
    FlowingWater: Turns the first attack of each turn back on the enemies.

Purpose:
    This module lets a Monk use the strength of enemies against them.
    A blow lands on another enemy next to the hero, or on the attacker when there is none.
    An arrow flies back to the archer, and the blow of a boss only misses.

Description:
    FlowingWater is asked by CombatSystem and SpellHarm before an attack is resolved.
    The hero's CraftComponent remembers the turn of the last attack that was turned.
    The damage is the attacker's own, lowered by the Defense of whoever takes it.
"""

from __future__ import annotations

from aog.core.base_event import BaseEvent
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.events.attack_hit_event import AttackHitEvent
from aog.events.attack_missed_event import AttackMissedEvent
from aog.systems.death_system import DeathSystem
from aog.systems.defense_rules import DefenseRules
from aog.systems.echo.echo_rules import EchoRules
from aog.systems.stats_system import StatsSystem

FLOWING = "flowing_water"


class FlowingWater:
    def __init__(self, stats: StatsSystem, death: DeathSystem) -> None:
        self._stats = stats
        self._death = death

    @staticmethod
    def _ready(world: World, player: Entity) -> bool:
        """True once a turn while the hero flows; asking uses it up."""
        craft = player.craft
        if craft is None or FLOWING not in player.status.buffs or craft.flow_tick == world.ticks:
            return False
        craft.flow_tick = world.ticks
        return True

    def turn_blow(
        self, world: World, attacker: Entity, player: Entity, events: list[BaseEvent]
    ) -> bool:
        """Turn a melee blow away; False when it has to be resolved as usual."""
        if not self._ready(world, player):
            return False
        events.append(AttackMissedEvent(attacker.eid, player.eid))
        if attacker.monster is not None and attacker.monster.boss:
            world.log(f"You flow around the {attacker.name}'s blow.", heard=True)
            return True
        others = [
            m
            for m in world.monsters()
            if m is not attacker and m.position.distance_to(player.position) == 1
        ]
        victim = min(others, key=lambda m: (m.health.hp, m.eid), default=attacker)
        power = attacker.combat.base_attack + world.rng.randint(0, 2)
        dealt = self._hurt(world, player, victim, power, events)
        whom = "itself" if victim is attacker else f"the {victim.name}"
        world.log(f"You guide the {attacker.name}'s blow into {whom} for {dealt}.", heard=True)
        return True

    def turn_arrow(
        self, world: World, archer: Entity, player: Entity, power: int, events: list[BaseEvent]
    ) -> bool:
        if not self._ready(world, player):
            return False
        events.append(AttackMissedEvent(archer.eid, player.eid))
        if archer.alive:
            dealt = self._hurt(world, player, archer, power, events)
            world.log(f"The arrow flies back at the {archer.name} for {dealt}!", heard=True)
        return True

    def _hurt(
        self, world: World, player: Entity, victim: Entity, power: int, events: list[BaseEvent]
    ) -> int:
        dealt = DefenseRules.hit(power, self._stats.defense(victim))
        dealt = EchoRules.dealt(player, dealt)
        victim.health.hp -= dealt
        victim.awareness.notice(player.position.point)
        events.append(AttackHitEvent(player.eid, victim.eid, dealt, False, 0))
        if victim.health.hp <= 0:
            self._death.kill(world, victim, events)
        return dealt
