"""
Classes or Structs:
    DecoyedAi: Behaviour of an enemy that attacks the Rogue's dummy.

Purpose:
    This module lets a fooled enemy waste its turns on something made of straw.
    It walks up to the dummy and hits it, whatever its kind would normally do.
    Shots, spells and calls for help all wait until the trick is over.

Description:
    DecoyedAi is a small Strategy that MonsterBrain asks before any other behaviour.
    The try_act method returns False when the monster isn't fooled.
    Walking uses the same path rules as ChaseAi.
"""

from __future__ import annotations

from aog.ai.chase_ai import ChaseAi
from aog.core.base_event import BaseEvent
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.events.status_applied_event import StatusAppliedEvent
from aog.systems.crafts.constants import DECOYED
from aog.systems.crafts.decoy import Decoy


class DecoyedAi:
    @staticmethod
    def try_act(world: World, monster: Entity, events: list[BaseEvent]) -> bool:
        spot = Decoy.lure(world, monster)
        if spot is None:
            return False
        assert monster.monster is not None
        monster.monster.brain.interrupt()
        if Decoy.beside(monster.position.point, spot):
            events.append(StatusAppliedEvent(monster.eid, DECOYED, 0))
        elif "rooted" not in monster.status.buffs:
            ChaseAi.step_toward(world, monster, spot, events)
        return True
