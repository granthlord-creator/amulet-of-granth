"""
Classes or Structs:
    FlowingWater: Turns the first attack of each turn back on the enemies.

Purpose:
    This module lets a Monk use the strength of enemies against them.
    A blow lands on another enemy next to the hero, or on the attacker when there is none.
    After an Empty Step, the enemy who took the hero's place is hit instead.

Description:
    FlowingWater is asked by CombatSystem and SpellHarm before an attack is resolved.
    The hero's CraftComponent remembers the turn of the last attack that was turned.
    The damage is the attacker's own, lowered by the Defense of whoever takes it.
"""

from __future__ import annotations

from aog.content import modifier_keys as mk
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

    def _ready(self, world: World, player: Entity) -> bool:
        """True once a turn while the hero flows, or twice in Still Water; asking uses it up."""
        craft = player.craft
        if craft is None or FLOWING not in player.status.buffs:
            return False
        if craft.flow_tick != world.ticks:
            craft.flow_tick, craft.flow_used = world.ticks, 0
        limit = 2 if self._stats.modifiers.of(player).has(mk.STILL_WATER) else 1
        if craft.flow_used >= limit:
            return False
        craft.flow_used += 1
        return True

    @staticmethod
    def _stand_in(world: World, player: Entity) -> Entity | None:
        """The enemy that an Empty Step left in the hero's place; it is only hit once."""
        craft = player.craft
        if craft is None or craft.stand_in < 0:
            return None
        eid, craft.stand_in = craft.stand_in, -1
        return next((m for m in world.monsters() if m.eid == eid), None)

    def turn_blow(
        self, world: World, attacker: Entity, player: Entity, events: list[BaseEvent]
    ) -> bool:
        """Turn a melee blow away; False when it has to be resolved as usual."""
        stand_in = self._stand_in(world, player)
        if stand_in is None and not self._ready(world, player):
            return False
        events.append(AttackMissedEvent(attacker.eid, player.eid))
        boss = attacker.monster is not None and attacker.monster.boss
        if boss and stand_in in (None, attacker):
            world.log(f"You flow around the {attacker.name}'s blow.", heard=True)
            return True
        others = [
            m
            for m in world.monsters()
            if m is not attacker and m.position.distance_to(player.position) == 1
        ]
        weakest = min(others, key=lambda m: (m.health.hp, m.eid), default=attacker)
        victim = stand_in or weakest
        power = attacker.combat.base_attack + world.rng.randint(0, 2)
        dealt = self.hurt(world, player, victim, power, events)
        whom = "itself" if victim is attacker else f"the {victim.name}"
        world.log(f"You guide the {attacker.name}'s blow into {whom} for {dealt}.", heard=True)
        return True

    def turn_arrow(
        self, world: World, archer: Entity, player: Entity, power: int, events: list[BaseEvent]
    ) -> bool:
        stand_in = self._stand_in(world, player)
        if stand_in is None and not self._ready(world, player):
            return False
        events.append(AttackMissedEvent(archer.eid, player.eid))
        if stand_in not in (None, archer):
            dealt = self.hurt(world, player, stand_in, power, events)
            world.log(f"The arrow hits the {stand_in.name} for {dealt}!", heard=True)
        elif archer.alive:
            dealt = self.hurt(world, player, archer, power, events)
            world.log(f"The arrow flies back at the {archer.name} for {dealt}!", heard=True)
        return True

    def hurt(
        self,
        world: World,
        player: Entity,
        victim: Entity,
        power: int,
        events: list[BaseEvent],
        striker: Entity | None = None,
    ) -> int:
        """Hurt an enemy with the strength of another one, which may strike the blow itself."""
        dealt = DefenseRules.hit(power, self._stats.defense(victim))
        dealt = EchoRules.dealt(player, dealt)
        victim.health.hp -= dealt
        victim.awareness.notice(player.position.point)
        events.append(AttackHitEvent((striker or player).eid, victim.eid, dealt, False, 0))
        if victim.health.hp <= 0:
            self._death.kill(world, victim, events)
        return dealt
