"""
Classes or Structs:
    DebugLoadingState: Builds the debug arena in the background and then opens it.

Purpose:
    This module keeps the window alive while the arena run is created.
    Unlike the normal loading screen it never writes a save file.
    When the arena is ready it switches to the debug playing screen.

Description:
    DebugLoadingState submits a BuildArenaJob to the TaskRunner and polls its handle each frame.
    Subclasses replace the job, the text and the way the finished run is opened.
    Screens are created through the StateFactoryProtocol, the Abstract Factory of the game.
"""

from __future__ import annotations

import pygame

from aog.app.app_services import AppServices
from aog.concurrency.task_handle import TaskHandle
from aog.content.character_choice import CharacterChoice
from aog.rendering.constants import SCREEN_WIDTH
from aog.states.base_game_state import BaseGameState
from aog.states.debug.arena_timeline_factory import ArenaTimelineFactory
from aog.states.debug.build_arena_job import BuildArenaJob
from aog.states.game_state_machine import GameStateMachine
from aog.states.state_factory_protocol import StateFactoryProtocol
from aog.states.turning_hourglass import TurningHourglass
from aog.timeline.timeline import Timeline

ARENA_SEED = 7
LOADING_CYCLE = 2.0


class DebugLoadingState(BaseGameState):
    message = "Raising the arena..."

    def __init__(
        self,
        services: AppServices,
        machine: GameStateMachine,
        states: StateFactoryProtocol,
        choice: CharacterChoice,
    ) -> None:
        self._services = services
        self._machine = machine
        self._states = states
        self._choice = choice
        self._job: TaskHandle[Timeline] | None = None
        self._hourglass = TurningHourglass(services.theme)
        self._clock = 0.0

    def enter(self) -> None:
        self._job = self._submit()

    def _submit(self) -> TaskHandle[Timeline]:
        factory = ArenaTimelineFactory(self._services.assets.rules)
        return self._services.runner.submit(BuildArenaJob(factory, ARENA_SEED, self._choice))

    def _open(self, timeline: Timeline) -> None:
        self._machine.change(self._states.debug_playing(timeline))

    def handle_event(self, event: pygame.event.Event) -> None:
        if event.type == pygame.QUIT:
            self._machine.quit()

    def update(self, dt: float) -> None:
        self._clock += dt
        if self._job is None or not self._job.is_done():
            return
        timeline = self._job.result()
        self._job = None
        self._open(timeline)

    def draw(self, screen: pygame.Surface) -> None:
        theme = self._services.theme
        theme.backdrop.draw(screen, self._clock)
        self._hourglass.draw(screen, (SCREEN_WIDTH // 2, 320), self._clock, LOADING_CYCLE)
        theme.headings.draw(screen, self.message, SCREEN_WIDTH // 2, 490, 34)
