"""
Classes or Structs:
    HealingBan: Takes back healing from a hero whose god has forbidden it.

Purpose:
    This module carries the scoldings of Ulla and Veshka.
    One halves all healing, and the other allows none at all for a while.
    Doing it in one place saves every potion and spell from asking about gods.

Description:
    HealingBan looks at the healing events of the finished action and lowers the health again.
    The events are corrected too, so the floating numbers tell the truth.
    It never lowers the health below 1.
"""

from __future__ import annotations

from aog.core.base_event import BaseEvent
from aog.ecs.entity import Entity
from aog.events.entity_healed_event import EntityHealedEvent
from aog.systems.faith.constants import OVERFED, UNHEALED


class HealingBan:
    @staticmethod
    def settle(hero: Entity, events: list[BaseEvent]) -> None:
        buffs = hero.status.buffs
        part = 1 if OVERFED in buffs else 2 if UNHEALED in buffs else 0
        if not part:
            return
        for index, event in enumerate(events):
            if isinstance(event, EntityHealedEvent) and event.eid == hero.eid:
                lost = event.amount // part
                events[index] = EntityHealedEvent(hero.eid, event.amount - lost)
                hero.health.hp = max(1, hero.health.hp - lost)
