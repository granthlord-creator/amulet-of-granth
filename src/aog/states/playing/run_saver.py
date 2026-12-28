"""
Classes or Structs:
    RunSaver: Saves the current run in the background and knows how it went.

Purpose:
    This module protects a run from crashes and power cuts.
    It saves on every floor the hero reaches, and whenever the player asks for it.
    A save that fails is reported at once, so nobody relies on a file that does not exist.

Description:
    RunSaver drafts the run on the main thread and hands a SaveGameJob to the TaskRunner.
    It polls the handles each frame, then lights the save sign or shows a warning banner.
    Test runs never save by themselves, because they must not touch the player's file.
"""

from __future__ import annotations

from aog.app.app_services import AppServices
from aog.concurrency.task_handle import TaskHandle
from aog.persistence.delete_save_job import DeleteSaveJob
from aog.persistence.save_game_job import SaveGameJob
from aog.states.playing.game_session import GameSession

SIGN_TIME = 1.6
WARNING_TIME = 4.0
WARNING = "Could not save the game!"


class RunSaver:
    def __init__(self, services: AppServices, session: GameSession) -> None:
        self._services = services
        self._session = session
        self._pending: list[TaskHandle[bool]] = []
        self.sign_left = 0.0

    def autosave(self) -> None:
        """Save on arriving at a floor, unless there is nothing left to protect."""
        world = self._session.world
        if world.player.alive and not world.won and not self._services.options.testing:
            self._pending.append(self.save())

    def save_now(self) -> TaskHandle[bool]:
        """Save because the player asked, and tell them how it went."""
        handle = self.save()
        self._pending.append(handle)
        return handle

    def save(self) -> TaskHandle[bool]:
        """Save without a word; the caller looks at the result."""
        serializer = self._services.assets.serializer
        draft = serializer.draft(self._session.timeline, self._session.exploration)
        return self._services.runner.submit(SaveGameJob(self._services.saves, draft))

    def delete(self) -> TaskHandle[bool]:
        return self._services.runner.submit(DeleteSaveJob(self._services.saves))

    def update(self, dt: float) -> None:
        self.sign_left = max(0.0, self.sign_left - dt)
        done = [handle for handle in self._pending if handle.is_done()]
        for handle in done:
            self._pending.remove(handle)
            if handle.result():
                self.sign_left = SIGN_TIME
            else:
                self.warn()

    def warn(self) -> None:
        self._session.banner.show(WARNING, WARNING_TIME)
