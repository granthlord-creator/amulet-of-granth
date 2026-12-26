"""
Classes or Structs:
    ElementReactions: Marks enemies and resolves what happens when two elements meet.

Purpose:
    This module is the heart of the Elementalist.
    A hit marks an enemy, and a different element uses the mark up for a reaction.
    The second element decides whether the enemy explodes, freezes, is rooted or spreads its mark.

Description:
    The touch method runs before the damage of a hit, so an explosion still works on a killing blow.
    Reaction damage goes through CombatSystem and never touches marks, so reactions can't chain.
    Each enemy reacts at most once per turn, which the REACTED buff remembers.
"""

from __future__ import annotations

from aog.content import modifier_keys as mk
from aog.core.base_event import BaseEvent
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.events.element_reacted_event import ElementReactedEvent
from aog.systems.combat_system import CombatSystem
from aog.systems.echo.echo_rules import EchoRules
from aog.systems.elements.constants import (
    BLAST_POWER,
    BURST,
    EARTH,
    FIRE,
    FREEZE_TURNS,
    FROST,
    JUMP_POWER,
    JUMP_RANGE,
    LIGHTNING,
    REACTED,
    ROOT_TURNS,
)
from aog.systems.elements.element_control import ElementControl
from aog.systems.elements.element_marks import ElementMarks
from aog.systems.elements.element_touch import ElementTouch
from aog.systems.stats_system import StatsSystem


class ElementReactions:
    def __init__(self, combat: CombatSystem, stats: StatsSystem, control: ElementControl) -> None:
        self._combat = combat
        self._stats = stats
        self.control = control

    def gifted(self, hero: Entity) -> bool:
        """Whether the elemental hits of this creature leave marks."""
        return hero.is_player and self._stats.modifiers.of(hero).has(mk.ELEMENT_MARKS)

    def touch(
        self, world: World, hero: Entity, target: Entity, element: str, events: list[BaseEvent]
    ) -> ElementTouch:
        """Mark the target, or let its mark react with this element."""
        if target.is_player or not target.alive or not self.gifted(hero):
            return ElementTouch.NONE
        first = ElementMarks.of(target)
        if first in ("", element):
            ElementMarks.put(target, element)
            return ElementTouch.MARKED
        if REACTED in target.status.buffs:
            return ElementTouch.NONE
        ElementMarks.clear(target)
        target.status.buffs[REACTED] = 1
        if not hero.is_echo and self._stats.modifiers.of(hero).has(mk.QUICK_CHANGE):
            world.cooldowns[BURST] = 0
        self._react(world, hero, target, first, element, events)
        return ElementTouch.REACTED

    def _react(
        self,
        world: World,
        hero: Entity,
        target: Entity,
        first: str,
        second: str,
        events: list[BaseEvent],
    ) -> None:
        reached = self._reached(world, target, second)
        events.append(ElementReactedEvent(target.eid, first, second, tuple(e.eid for e in reached)))
        if second == FIRE:
            for victim in (target, *reached):
                self._hurt(world, hero, victim, BLAST_POWER, "explosion", events)
        elif second == FROST:
            self.control.stop(target, "frozen", FREEZE_TURNS, events)
        elif second == LIGHTNING:
            for victim in reached:
                self._hurt(world, hero, victim, JUMP_POWER, "lightning", events)
        elif second == EARTH:
            self.control.stop(target, "rooted", ROOT_TURNS, events)
        else:
            for victim in reached:
                ElementMarks.put(victim, first)

    @classmethod
    def _reached(cls, world: World, target: Entity, second: str) -> list[Entity]:
        """The other enemies that this reaction touches."""
        if second in (FROST, EARTH):
            return []
        if second == LIGHTNING:
            nearest = cls.nearest(world, target, JUMP_RANGE)
            return [nearest] if nearest is not None else []
        near = (m for m in world.monsters() if m is not target)
        return [m for m in near if m.position.distance_to(target.position) <= 1]

    @staticmethod
    def nearest(world: World, target: Entity, reach: int) -> Entity | None:
        """The closest other enemy within reach of the target."""
        spots = [
            (m.position.distance_to(target.position), m.eid, m)
            for m in world.monsters()
            if m is not target and m.position.distance_to(target.position) <= reach
        ]
        return min(spots, key=lambda spot: spot[:2])[2] if spots else None

    def _hurt(
        self,
        world: World,
        hero: Entity,
        victim: Entity,
        power: int,
        name: str,
        events: list[BaseEvent],
    ) -> None:
        if not victim.alive:
            return
        amount = self._stats.ability_damage(hero, power)
        dealt = self._combat.spell_hit(world, hero, victim, amount, events)
        owner = EchoRules.owner(hero)
        world.log(f"{owner} {name} hits the {victim.name} for {dealt}.", heard=True)
