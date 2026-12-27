"""
Classes or Structs:
    CurseHeirs: Moves the curse of a dead enemy on to another one.

Purpose:
    This module lets a Blood Warlock curse a whole crowd with a few casts.
    The heir is the nearest enemy in sight of the dead one that isn't cursed yet.
    It only gets the turns that were left, so a curse always runs out in the end.

Description:
    CurseHeirs is stateless and is called by DeathSystem once an enemy is really dead.
    A curse without any turns left has no heir, and Blood Harvest uses that to end its curses.
    The heir also pays back spent health when it dies.
"""

from __future__ import annotations

from aog.content import modifier_keys as mk
from aog.core.base_event import BaseEvent
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.events.status_applied_event import StatusAppliedEvent
from aog.systems.bones.bone_rules import BoneRules
from aog.systems.crafts.constants import BLOOD_CURSE, INHERIT_REACH
from aog.systems.traits.modifiers import Modifiers
from aog.world.line_of_fire import LineOfFire

TURNS = 1


class CurseHeirs:
    @classmethod
    def pass_on(
        cls, world: World, victim: Entity, mods: Modifiers, events: list[BaseEvent]
    ) -> None:
        curse = victim.status.dots.get(BLOOD_CURSE)
        if curse is None or curse[TURNS] <= 0 or not mods.has(mk.INHERITANCE):
            return
        heir = cls._heir(world, victim)
        if heir is None:
            return
        heir.status.dots[BLOOD_CURSE] = list(curse)
        heir.awareness.notice(world.hero.position.point)
        events.append(StatusAppliedEvent(heir.eid, BLOOD_CURSE, curse[TURNS]))
        world.log(f"The {heir.name} inherits the curse.")

    @staticmethod
    def _heir(world: World, victim: Entity) -> Entity | None:
        start, near = victim.position.point, []
        for other in world.monsters():
            distance = other.position.distance_to(victim.position)
            if other is victim or distance > INHERIT_REACH or BoneRules.is_pile(other):
                continue
            if BLOOD_CURSE in other.status.dots or other.health.hp <= 0:
                continue
            if distance <= 1 or LineOfFire.clear_shot(
                world.game_map, start, other.position.point, INHERIT_REACH
            ):
                near.append((distance, other.eid, other))
        return min(near, key=lambda entry: entry[:2])[2] if near else None
