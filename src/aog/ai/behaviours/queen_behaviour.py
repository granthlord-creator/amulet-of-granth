"""
Classes or Structs:
    QueenBehaviour: Chooses what Queen Ossaria does with her turn.

Purpose:
    This module gives the Queen her way of fighting.
    She walks towards the hero and mixes in one attack at a time.
    Which attacks she uses depends on the distance and on how far the fight has gone.

Description:
    QueenBehaviour is a Strategy tried before the ordinary chase.
    QueenAttacks starts whatever is chosen here, and ChaseAi does the walking and hitting.
    Dice come from the world, so a replay chooses the same attacks.
"""

from __future__ import annotations

from collections.abc import Callable

from aog.ai.behaviours.base_behaviour import BaseBehaviour
from aog.core.base_event import BaseEvent
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.systems.court import constants as c
from aog.systems.court.court_rules import CourtRules
from aog.systems.court.queen_attacks import QueenAttacks

Attack = Callable[[World, Entity, list[BaseEvent]], None]


class QueenBehaviour(BaseBehaviour):
    def __init__(self, attacks: QueenAttacks) -> None:
        self._attacks = attacks

    def try_act(self, world: World, monster: Entity, events: list[BaseEvent]) -> bool:
        assert monster.monster is not None
        monster.monster.brain.provoked = True
        monster.awareness.last_seen = world.player.position.point
        if self._attacks.busy(world, monster):
            return True
        if c.CALM_KEY in monster.status.buffs or not world.is_visible(*monster.position.point):
            return False
        choices = self._choices(world, monster)
        if not choices:
            return False
        world.rng.choice(choices)(world, monster, events)
        return True

    def _choices(self, world: World, queen: Entity) -> list[Attack]:
        """What she could start now; the veil goes before everything else."""
        court, attacks, buffs = CourtRules.court(queen), self._attacks, queen.status.buffs
        free = not court.shielded
        if free and court.waves >= c.VEIL_AFTER and c.VEIL_KEY not in buffs:
            return [attacks.veil]
        distance = queen.position.distance_to(world.player.position)
        if distance <= 1:
            return [attacks.sweep] if c.SWEEP_KEY not in buffs else []
        if distance > c.FAR_REACH:
            return []
        ready = [
            (c.ROSES_KEY, attacks.roses, True),
            (c.HANDS_KEY, attacks.hands, True),
            (c.FLAME_KEY, attacks.flame, free and court.waves >= c.FLAME_AFTER),
        ]
        return [attack for key, attack, allowed in ready if allowed and key not in buffs]
