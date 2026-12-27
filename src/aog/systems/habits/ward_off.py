"""
Classes or Structs:
    WardOff: Strikes an enemy that steps next to a hero with a greatsword.

Purpose:
    This module makes it dangerous to walk up to a greatsword.
    The hero hits whoever steps next to them, once per turn and with a part of a normal hit.
    Stepping next to an enemy yourself gives nothing.

Description:
    WardOff is asked by the TimeSystem after every action of a monster that noticed the hero.
    It compares where the monster stood before and after, so every kind of movement counts.
    The turn of the last hit is remembered in the stamps of the hero.
"""

from __future__ import annotations

from aog.content import modifier_keys as mk
from aog.core.base_event import BaseEvent
from aog.core.types import Point
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.systems.combat_system import CombatSystem
from aog.systems.habits.constants import WARD_STAMP


class WardOff:
    def __init__(self, combat: CombatSystem) -> None:
        self._combat = combat

    def stepped(
        self, world: World, monster: Entity, start: Point, events: list[BaseEvent]
    ) -> None:
        """React to a monster that has just acted."""
        hero = world.hero
        if monster.position.point == start or not monster.alive or not hero.alive:
            return
        (x, y), (hx, hy) = start, hero.position.point
        came = max(abs(x - hx), abs(y - hy)) > 1
        if not came or monster.position.distance_to(hero.position) > 1:
            return
        mods, stamps = self._combat.traits(hero), hero.status.stamps
        share = mods.get(mk.WARD_OFF)
        if not share or stamps.get(WARD_STAMP) == world.ticks or not world.spotted(monster):
            return
        stamps[WARD_STAMP] = world.ticks
        world.log(f"Your blade meets the {monster.name}.")
        # Patient swords only make the hero's own attacks weaker, not this one.
        whole = 100 - mods.get(mk.PATIENT)
        self._combat.player_attack(
            world, hero, monster, events, multiplier=share / whole, glancing=True
        )
