"""
Classes or Structs:
    GameApp: Owns the window, the main loop and the shared services.

Purpose:
    This module starts pygame, opens the window and runs frames until the game ends.
    It builds the shared services once and hands them to the screens.
    It opens the audio mixer and shuts the worker threads down cleanly so pending saves are written.

Description:
    GameApp wires services by Dependency Injection and drives the GameStateMachine.
    Each frame it drains thread-safe events, passes input to the screen, updates and draws.
    The window, input and drawing stay on the main thread while jobs run on the TaskRunner.
"""

from __future__ import annotations

import logging

import pygame

from aog.achievements import ConsoleAchievementService
from aog.app.app_config import LaunchOptions
from aog.app.app_services import AppServices
from aog.app.smoke_test_driver import SmokeTestDriver
from aog.audio.audio_service_factory import AudioServiceFactory
from aog.concurrency.task_runner import TaskRunner
from aog.core.event_bus import EventBus
from aog.persistence.save_repository import SaveRepository
from aog.rendering.constants import FPS, SCREEN_HEIGHT, SCREEN_WIDTH
from aog.rendering.font_book import FontBook
from aog.settings.settings_repository import SettingsRepository
from aog.settings.settings_store import SettingsStore
from aog.states.game_state_machine import GameStateMachine
from aog.states.state_factory import StateFactory
from aog.ui.theme import UiTheme

logger = logging.getLogger(__name__)

WINDOW_TITLE = "The Amulet of Granth"
KEY_REPEAT = (200, 90)
MAX_FRAME_TIME = 0.05


class GameApp:
    def __init__(self, options: LaunchOptions) -> None:
        self._options = options

    def run(self) -> None:
        AudioServiceFactory.configure_mixer()
        pygame.init()
        pygame.display.set_caption(WINDOW_TITLE)
        screen = pygame.display.set_mode(
            (SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SCALED | pygame.RESIZABLE
        )
        pygame.key.set_repeat(*KEY_REPEAT)
        fonts = FontBook()
        runner = TaskRunner()
        # Automatic test runs must not depend on the player's own settings.
        store = SettingsStore() if self._options.testing else SettingsStore(
            SettingsRepository(), runner
        )
        services = AppServices(
            runner=runner,
            bus=EventBus(),
            fonts=fonts,
            theme=UiTheme.build(fonts),
            saves=SaveRepository(),
            options=self._options,
            audio=AudioServiceFactory.create(runner, enabled=not self._options.testing),
            settings=store,
            achievements=ConsoleAchievementService(),
        )
        try:
            self._loop(screen, services)
        finally:
            services.settings.save()
            services.achievements.shutdown()
            services.audio.shutdown()
            services.runner.shutdown(wait=True)
            pygame.quit()

    def _loop(self, screen: pygame.Surface, services: AppServices) -> None:
        machine = GameStateMachine()
        machine.change(StateFactory(services, machine).boot())
        smoke = SmokeTestDriver(self._options) if self._options.testing else None
        clock = pygame.time.Clock()
        while machine.running:
            machine.apply_pending()
            state = machine.current
            dt = min(clock.tick(FPS) / 1000, MAX_FRAME_TIME)
            services.bus.drain_pending()
            services.audio.update(dt)
            services.achievements.update()
            if smoke is not None:
                smoke.before_frame(state)
            for event in pygame.event.get():
                state.handle_event(event)
            state.update(dt)
            state.draw(screen)
            pygame.display.flip()
            if smoke is not None and smoke.after_frame(state, screen):
                break
        machine.close()
        logger.info("main loop finished")
