"""
Classes or Structs:
    AbsorbRules: Swallows an enemy spell or arrow and turns it into mana.

Purpose:
    This module gives the Elementalist an answer to archers and casters.
    The next enemy spell or arrow does nothing at all, and its force becomes mana.
    It works once and then has to recharge.

Description:
    The waiting is a buff on the hero that AbsorbAbility starts.
    SpellExecutor asks swallow before a spell does anything to its victim.
    The mana is a fixed share of the maximum, so it grows with the hero.
"""

from __future__ import annotations

from aog.core.base_event import BaseEvent
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.events.status_applied_event import StatusAppliedEvent
from aog.systems.elements.constants import ABSORB, ABSORB_SHARE, ABSORBED
from aog.systems.mana.mana_system import ManaSystem


class AbsorbRules:
    def __init__(self, mana: ManaSystem) -> None:
        self._mana = mana

    def gain(self, hero: Entity) -> int:
        return self._mana.max_mana(hero) // ABSORB_SHARE

    def swallow(
        self, world: World, caster: Entity, victim: Entity, name: str, events: list[BaseEvent]
    ) -> bool:
        """Whether the hero takes in this spell instead of being hit by it."""
        if not victim.is_player or caster.is_player or ABSORB not in victim.status.buffs:
            return False
        del victim.status.buffs[ABSORB]
        gained = self._mana.restore(victim, self.gain(victim))
        events.append(StatusAppliedEvent(victim.eid, ABSORBED, gained))
        who = "Your Echo absorbs" if victim.is_echo else "You absorb"
        world.log(f"{who} the {caster.name}'s {name} and gain {gained} mana.", heard=True)
        return True
