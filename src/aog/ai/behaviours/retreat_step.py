"""
Classes or Structs:
    RetreatStep: Lets a monster that fights from afar back away from the player.

Purpose:
    This module keeps shooters and helpers from standing still beside the player.
    Each step back is followed by another action, so the player can always catch up.
    It holds the shared rule in one place for every monster that keeps its distance.

Description:
    RetreatStep is a stateless helper used by several behaviour strategies.
    It compares the distance with the retreat range in the MonsterTemplate and moves with FleeAi.
    The BrainComponent counts the retreats, so a monster stands its ground after a few of them.
"""
from __future__ import annotations

from aog.ai.behaviours.constants import MAX_RETREATS
from aog.ai.flee_ai import FleeAi
from aog.core.base_event import BaseEvent
from aog.ecs.entity import Entity
from aog.ecs.world import World


class RetreatStep:
    @staticmethod
    def try_step(world: World, monster: Entity, events: list[BaseEvent]) -> bool:
        """Step back when the player is too close; never twice in a row."""
        assert monster.monster is not None
        brain = monster.monster.brain
        distance = monster.position.distance_to(world.player.position)
        too_close = distance <= world.content.monsters[monster.monster.kind].retreat_range
        may_retreat = not brain.backed_off and brain.retreats < MAX_RETREATS
        brain.backed_off = too_close and may_retreat and FleeAi.try_flee(world, monster, events)
        brain.retreats += brain.backed_off
        return brain.backed_off
