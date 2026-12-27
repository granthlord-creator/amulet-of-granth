"""
Classes or Structs:
    RepelHabit: Lets a light crossbow push an enemy away that stood next to the hero.

Purpose:
    This module gives the light crossbow room to breathe.
    A bolt at point-blank range throws the enemy back a few tiles.
    A Rude crossbow also takes a turn from an enemy that crashes into something.

Description:
    RepelHabit has a trick handler, the same Strategy interface that the Ranger's shots use.
    GameRules registers it with the RangedSystem under the name in REPEL_TRICK.
    The distance is measured from the tile the bolt was shot from.
"""

from __future__ import annotations

from aog.content import modifier_keys as mk
from aog.core.base_event import BaseEvent
from aog.ecs.entity import Entity
from aog.ecs.projectile import Projectile
from aog.ecs.world import World
from aog.systems.habits.shot_habits import REPEL_TRICK
from aog.systems.habits.shove_habit import ShoveHabit
from aog.systems.ranged.trick_shot import TrickHandler


class RepelHabit:
    def __init__(self, shoves: ShoveHabit) -> None:
        self._shoves = shoves
        self.handlers: dict[str, TrickHandler] = {REPEL_TRICK: self.repel}

    def repel(
        self, world: World, projectile: Projectile, target: Entity, events: list[BaseEvent]
    ) -> None:
        (x, y), (ox, oy) = target.position.point, projectile.origin
        if max(abs(x - ox), abs(y - oy)) > 1 or not target.alive:
            return
        shooter = world.actor(projectile.owner_eid) or world.player
        tiles = int(projectile.data.get(mk.REPEL, 0))
        stopped = self._shoves.push(world, shooter, target, projectile.origin, tiles, events)
        if stopped and projectile.data.get(mk.RUDE):
            self._shoves.daze(target, events)
