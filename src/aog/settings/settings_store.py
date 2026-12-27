"""
Classes or Structs:
    SettingsStore: Owner of the live settings that announces and saves changes.

Purpose:
    This module makes a changed setting take effect at once, everywhere.
    Sound, text and keys do not need to know the settings screen.
    Without a file it still works, which keeps tests away from the player's own settings.

Description:
    SettingsStore implements the Observer pattern with plain listener functions.
    The changed method runs the listeners, and save hands a copy to a worker when needed.
    The file is read once while the game starts, before the window shows anything.
"""

from __future__ import annotations

from collections.abc import Callable

from aog.concurrency.task_runner import TaskRunner
from aog.settings.game_settings import GameSettings
from aog.settings.save_settings_job import SaveSettingsJob
from aog.settings.settings_repository import SettingsRepository

Listener = Callable[[GameSettings], None]


class SettingsStore:
    def __init__(
        self, repository: SettingsRepository | None = None, runner: TaskRunner | None = None
    ) -> None:
        self._repository = repository
        self._runner = runner
        self._listeners: list[Listener] = []
        self._dirty = False
        self.settings = GameSettings.from_record(repository.read() if repository else None)

    def listen(self, listener: Listener) -> None:
        """Register a listener and tell it the current settings right away."""
        self._listeners.append(listener)
        listener(self.settings)

    def changed(self) -> None:
        self._dirty = True
        for listener in self._listeners:
            listener(self.settings)

    def save(self) -> None:
        """Write the settings in the background if anything changed."""
        if self._dirty and self._repository is not None and self._runner is not None:
            self._runner.submit(SaveSettingsJob(self._repository, self.settings.to_record()))
        self._dirty = False
