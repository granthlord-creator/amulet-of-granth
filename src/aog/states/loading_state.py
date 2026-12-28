"""
Classes or Structs:
    LoadingState: Builds a new run or restores a saved one in the background.

Purpose:
    This module keeps the window alive while a whole dungeon is generated or a save is loaded.
    Generating fifteen floors can take a moment.
    When a new run is ready it starts play and, outside tests, saves right away.

Description:
    LoadingState submits a NewGameJob or LoadGameJob to the TaskRunner and polls the handle.
    Each job builds its world from its own seed, so the result never depends on thread timing.
    A missing or broken save falls back to class selection, as the original game did.
"""

from __future__ import annotations

import time

import pygame

from aog.app.app_services import AppServices
from aog.concurrency.base_job import BaseJob
from aog.concurrency.task_handle import TaskHandle
from aog.content.character_choice import CharacterChoice
from aog.persistence.load_game_job import LoadGameJob
from aog.persistence.loaded_run import LoadedRun
from aog.persistence.new_game_job import NewGameJob
from aog.persistence.save_game_job import SaveGameJob
from aog.rendering.constants import SCREEN_WIDTH
from aog.states.base_game_state import BaseGameState
from aog.states.constants import SEED_RANGE
from aog.states.game_state_machine import GameStateMachine
from aog.states.state_factory_protocol import StateFactoryProtocol
from aog.states.turning_hourglass import TurningHourglass

LOADING_CYCLE = 2.0


class LoadingState(BaseGameState):
    def __init__(
        self,
        services: AppServices,
        machine: GameStateMachine,
        states: StateFactoryProtocol,
        seed: int | None = None,
        choice: CharacterChoice | None = None,
    ) -> None:
        self._services = services
        self._machine = machine
        self._states = states
        self._seed = seed
        self._choice = choice
        self._job: TaskHandle[LoadedRun | None] | None = None
        self._hourglass = TurningHourglass(services.theme)
        self._clock = 0.0

    @property
    def loading_save(self) -> bool:
        return self._choice is None

    def enter(self) -> None:
        serializer = self._services.assets.serializer
        job: BaseJob[LoadedRun | None]
        if self.loading_save:
            job = LoadGameJob(self._services.saves, serializer)
        else:
            seed = self._seed if self._seed is not None else int(time.time() * 1000) % SEED_RANGE
            assert self._choice is not None
            job = NewGameJob(serializer, seed, self._choice)
        self._job = self._services.runner.submit(job)

    def handle_event(self, event: pygame.event.Event) -> None:
        if event.type == pygame.QUIT:
            self._machine.quit()

    def update(self, dt: float) -> None:
        self._clock += dt
        if self._job is None or not self._job.is_done():
            return
        run = self._job.result()
        self._job = None
        if run is None:
            self._machine.change(self._states.character_select(None))
            return
        if not self.loading_save and not self._services.options.testing:
            draft = self._services.assets.serializer.draft(run.timeline)
            self._services.runner.submit(SaveGameJob(self._services.saves, draft))
        self._machine.change(self._states.playing(run.timeline, run.exploration))

    def draw(self, screen: pygame.Surface) -> None:
        theme = self._services.theme
        theme.backdrop.draw(screen, self._clock)
        self._hourglass.draw(screen, (SCREEN_WIDTH // 2, 320), self._clock, LOADING_CYCLE)
        label = "Reading the sands..." if self.loading_save else "Shaping the Dungeon..."
        theme.headings.draw(screen, label, SCREEN_WIDTH // 2, 490, 34)
