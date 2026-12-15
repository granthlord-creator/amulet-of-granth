"""
Classes or Structs:
    BootState: First screen, loading game content in the background.

Purpose:
    This module loads the JSON content without freezing the window.
    Once content is ready it builds the shared game assets.
    It then routes to the title screen, class selection or straight into a test run.

Description:
    BootState submits a LoadContentJob to the TaskRunner and polls its handle each frame.
    GameAssets are built on the main thread because sprites need pygame.
    Routing depends on the LaunchOptions, such as a fixed seed or a smoke test.
"""

from __future__ import annotations

import logging

import pygame

from aog.app.app_services import AppServices
from aog.app.game_assets import GameAssets
from aog.concurrency.task_handle import TaskHandle
from aog.content.content_registry import ContentRegistry
from aog.factories.content_loader import ContentLoader
from aog.factories.load_content_job import LoadContentJob
from aog.rendering.constants import GREY, SCREEN_HEIGHT, SCREEN_WIDTH
from aog.states.base_game_state import BaseGameState
from aog.states.constants import DEFAULT_CLASS, MENU_BACKGROUND
from aog.states.game_state_machine import GameStateMachine
from aog.states.state_factory_protocol import StateFactoryProtocol

logger = logging.getLogger(__name__)


class BootState(BaseGameState):
    def __init__(
        self, services: AppServices, machine: GameStateMachine, states: StateFactoryProtocol
    ) -> None:
        self._services = services
        self._machine = machine
        self._states = states
        self._job: TaskHandle[ContentRegistry] | None = None

    def enter(self) -> None:
        self._job = self._services.runner.submit(LoadContentJob(ContentLoader()))

    def handle_event(self, event: pygame.event.Event) -> None:
        if event.type == pygame.QUIT:
            self._machine.quit()

    def update(self, dt: float) -> None:
        if self._job is None or not self._job.is_done():
            return
        content = self._job.result()
        self._job = None
        self._services.install_assets(GameAssets.build(content))
        logger.info(
            "content loaded: %d items, %d monsters", len(content.items), len(content.monsters)
        )
        options = self._services.options
        if options.testing:
            self._machine.change(
                self._states.new_game(options.seed, options.class_key or DEFAULT_CLASS)
            )
        elif options.seed is not None:
            self._machine.change(self._states.class_select(options.seed))
        else:
            self._machine.change(self._states.title())

    def draw(self, screen: pygame.Surface) -> None:
        screen.fill(MENU_BACKGROUND)
        self._services.text.draw(
            screen, "Loading...", (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2), GREY, 34, center=True
        )
