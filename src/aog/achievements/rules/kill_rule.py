"""
Classes or Structs:
    KillRule: Earned when a monster of one kind dies.

Purpose:
    This module covers achievements for defeating a certain monster.
    Both boss achievements use it with a different monster key.
    Any other monster can get an achievement the same way.

Description:
    KillRule is a Strategy that listens to EntityDiedEvent.
    It looks the dead entity up in the world and compares its kind.
    The player has no monster component, so the player's own death never counts.
"""

from __future__ import annotations

from typing import ClassVar

from aog.achievements.rules.base_achievement_rule import BaseAchievementRule
from aog.core.base_event import BaseEvent
from aog.events.entity_died_event import EntityDiedEvent
from aog.timeline.timeline import Timeline


class KillRule(BaseAchievementRule):
    event_type: ClassVar[type[BaseEvent]] = EntityDiedEvent

    def __init__(self, monster: str) -> None:
        self.monster = monster

    def is_met(self, event: BaseEvent, timeline: Timeline) -> bool:
        assert isinstance(event, EntityDiedEvent)
        victim = timeline.world.entity(event.eid).monster
        return victim is not None and victim.kind == self.monster
