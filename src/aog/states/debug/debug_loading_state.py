"""
Classes or Structs:
    DebugLoadingState: Builds the debug arena in the background and then opens it.

Purpose:
    This module keeps the window alive while the arena run is created.
    Unlike the normal loading screen it never writes a save file.
    When the arena is ready it switches to the debug playing screen.

Description:
    DebugLoadingState submits a BuildArenaJob to the TaskRunner and polls its handle each frame.
    The arena seed is fixed, so every debug session starts from the same room.
    Screens are created through the StateFactoryProtocol, the Abstract Factory of the game.
"""

from __future__ import annotations

import pygame

from aog.app.app_services import AppServices
from aog.concurrency.task_handle import TaskHandle
from aog.content.character_choice import CharacterChoice
from aog.rendering.constants import GREY, SCREEN_HEIGHT, SCREEN_WIDTH
from aog.states.base_game_state import BaseGameState
from aog.states.constants import MENU_BACKGROUND
from aog.states.debug.arena_timeline_factory import ArenaTimelineFactory
from aog.states.debug.build_arena_job import BuildArenaJob
from aog.states.game_state_machine import GameStateMachine
from aog.states.state_factory_protocol import StateFactoryProtocol
from aog.timeline.timeline import Timeline

ARENA_SEED = 7


class DebugLoadingState(BaseGameState):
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

    def enter(self) -> None:
        factory = ArenaTimelineFactory(self._services.assets.rules)
        self._job = self._services.runner.submit(BuildArenaJob(factory, ARENA_SEED, self._choice))

    def handle_event(self, event: pygame.event.Event) -> None:
        if event.type == pygame.QUIT:
            self._machine.quit()

    def update(self, dt: float) -> None:
        if self._job is None or not self._job.is_done():
            return
        timeline = self._job.result()
        self._job = None
        self._machine.change(self._states.debug_playing(timeline))

    def draw(self, screen: pygame.Surface) -> None:
        screen.fill(MENU_BACKGROUND)
        middle = (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)
        self._services.text.draw(screen, "Raising the arena...", middle, GREY, 34, center=True)
