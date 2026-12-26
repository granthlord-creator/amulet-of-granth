"""
Classes or Structs:
    SandlessWinRule: Earned by winning a run in which no Sand of Time was spent.

Purpose:
    This module rewards players who never lean on time magic.
    Rewinding, resting and coming back from death all cost Sands and spoil it.
    Peeking is free and Sands stolen by monsters were not spent, so neither matters.

Description:
    SandlessWinRule is a Strategy that listens to GameWonEvent.
    It asks the Timeline whether any Sand was spent in the run.
    The answer comes from data that is already saved, so it survives saving and loading.
"""

from __future__ import annotations

from typing import ClassVar

from aog.achievements.rules.base_achievement_rule import BaseAchievementRule
from aog.core.base_event import BaseEvent
from aog.events.game_won_event import GameWonEvent
from aog.timeline.timeline import Timeline


class SandlessWinRule(BaseAchievementRule):
    event_type: ClassVar[type[BaseEvent]] = GameWonEvent

    def is_met(self, event: BaseEvent, timeline: Timeline) -> bool:
        return not timeline.sand_spent
