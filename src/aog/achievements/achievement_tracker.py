"""
Classes or Structs:
    AchievementTracker: Watches a run and unlocks the achievements it earns.

Purpose:
    This module connects game events to the achievement service.
    Game rules only publish events and never know that achievements exist.
    It also decides what a rewind does to an achievement that was just earned.

Description:
    AchievementTracker is an Observer that subscribes to the event of each achievement's rule.
    An instant achievement goes to the service at once, and a settled one waits with its command.
    Each frame it unlocks waiting ones whose turn is final and drops those that were rewound.
"""

from __future__ import annotations

from aog.achievements.achievement_catalog import AchievementCatalog
from aog.achievements.achievement_protocol import AchievementProtocol
from aog.achievements.achievement_template import AchievementTemplate, AchievementTiming
from aog.commands.base_command import BaseCommand
from aog.core.base_event import BaseEvent
from aog.core.event_bus import EventBus
from aog.timeline.timeline import Timeline


class AchievementTracker:
    def __init__(
        self,
        bus: EventBus,
        timeline: Timeline,
        service: AchievementProtocol,
        catalog: AchievementCatalog | None = None,
    ) -> None:
        self._timeline = timeline
        self._service = service
        self._waiting: dict[str, BaseCommand] = {}
        self.subscriptions = [
            bus.subscribe(
                template.rule.event_type,
                lambda event, template=template: self._on_event(template, event),
            )
            for template in catalog or AchievementCatalog.shared()
        ]

    def _on_event(self, template: AchievementTemplate, event: BaseEvent) -> None:
        if self._service.is_unlocked(template.key):
            return
        if not template.rule.is_met(event, self._timeline):
            return
        if template.timing is AchievementTiming.INSTANT:
            self._service.unlock(template.key)
            return
        self._drop_rewound()
        self._waiting.setdefault(template.key, self._timeline.history[-1])

    def update(self) -> None:
        """Unlock what can no longer be rewound."""
        if not self._waiting:
            return
        self._drop_rewound()
        for key, command in list(self._waiting.items()):
            if not self._timeline.can_undo(command):
                self._unlock_waiting(key)

    def finish(self) -> None:
        """The player leaves the run, so every turn that still stands is final."""
        self._drop_rewound()
        for key in list(self._waiting):
            self._unlock_waiting(key)

    def _unlock_waiting(self, key: str) -> None:
        del self._waiting[key]
        self._service.unlock(key)

    def _drop_rewound(self) -> None:
        self._waiting = {k: c for k, c in self._waiting.items() if self._timeline.contains(c)}
