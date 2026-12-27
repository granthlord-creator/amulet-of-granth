"""
Classes or Structs:
    ElementStrike: Lands the elemental hits of class abilities.

Purpose:
    This module gives every ability of the Elementalist the same way to hit.
    The mark comes first, then the damage, and at the end the hero may switch elements.
    The rule for switching therefore lives in one place.

Description:
    An ability calls hit for each victim and passes the outcomes to settle.
    The hero moves on to the next element when marks were left and nothing reacted.
    Without that rule the same element would always be the one that reacts.
"""

from __future__ import annotations

from collections.abc import Collection

from aog.core.base_event import BaseEvent
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.systems.combat_system import CombatSystem
from aog.systems.echo.echo_rules import EchoRules
from aog.systems.elements.element_choice import ElementChoice
from aog.systems.elements.element_reactions import ElementReactions
from aog.systems.elements.element_touch import ElementTouch
from aog.systems.stats_system import StatsSystem


class ElementStrike:
    def __init__(
        self, combat: CombatSystem, stats: StatsSystem, reactions: ElementReactions
    ) -> None:
        self._combat = combat
        self.stats = stats
        self.reactions = reactions

    def hit(
        self,
        world: World,
        hero: Entity,
        target: Entity,
        element: str,
        damage: int,
        name: str,
        events: list[BaseEvent],
    ) -> ElementTouch:
        """Mark or react, then deal damage that ignores Defense."""
        touch = self.reactions.touch(world, hero, target, element, events)
        if target.alive:
            dealt = self._combat.spell_hit(world, hero, target, damage, events)
            owner = EchoRules.owner(hero)
            world.log(f"{owner} {name} hits the {target.name} for {dealt}.", heard=True)
        return touch

    @staticmethod
    def settle(hero: Entity, touches: Collection[ElementTouch]) -> None:
        """Switch to the next element after marks, but not after a reaction."""
        if ElementTouch.MARKED in touches and ElementTouch.REACTED not in touches:
            ElementChoice.switch(hero)
