"""
Classes or Structs:
    BaseAchievementRule: Abstract condition that earns an achievement.

Purpose:
    This module defines what every achievement condition must answer.
    A rule names the one event it cares about and checks whether it is enough.
    The tracker can then treat all achievements alike.

Description:
    BaseAchievementRule is the abstract base of the Strategy pattern.
    The tracker subscribes to event_type and calls is_met with the event and the timeline.
    Rules run on the main thread right after the turn and only read the run.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import ClassVar

from aog.core.base_event import BaseEvent
from aog.timeline.timeline import Timeline


class BaseAchievementRule(ABC):
    event_type: ClassVar[type[BaseEvent]]

    @abstractmethod
    def is_met(self, event: BaseEvent, timeline: Timeline) -> bool:
        """True when this event, in this run, earns the achievement."""
