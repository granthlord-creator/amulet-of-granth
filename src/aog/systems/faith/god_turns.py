"""
Classes or Structs:
    GodTurns: Ticks everything that a god does to the hero over several turns.

Purpose:
    This module heals the hero while a Supper lasts.
    It also notices when a borrowed turn has to be paid back.
    Keeping it out of StatusSystem leaves that class free of gods.

Description:
    GodTurns is called by StatusSystem once per turn, before the buffs count down.
    It reads the buffs of the hero and writes into the FaithComponent.
    Healing is announced with the same event as every other kind.
"""

from __future__ import annotations

from aog.core.base_event import BaseEvent
from aog.ecs.entity import Entity
from aog.events.entity_healed_event import EntityHealedEvent
from aog.systems.faith.constants import OWED, SUPPER, SUPPER_PCT, SUPPER_TURNS


class GodTurns:
    @staticmethod
    def tick(hero: Entity, most: int, events: list[BaseEvent]) -> None:
        """One turn passes for a hero with this maximum health."""
        faith, buffs = hero.faith, hero.status.buffs
        if faith is None:
            return
        if SUPPER in buffs:
            share = max(1, round(most * SUPPER_PCT / 100 / SUPPER_TURNS))
            healed = min(share, most - hero.health.hp)
            if healed > 0 and hero.health.hp > 0:
                hero.health.hp += healed
                events.append(EntityHealedEvent(hero.eid, healed))
        if buffs.get(OWED) == 1:
            faith.owes_turn = True
