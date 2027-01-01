"""
Classes or Structs:
    GameApp: Owns the window, the main loop and the shared services.

Purpose:
    This module starts pygame, opens the window and runs frames until the game ends.
    It builds the shared services once and hands them to the screens.
    It opens the audio mixer and shuts the worker threads down cleanly so pending saves are written.

Description:
    GameApp wires services by Dependency Injection and drives the GameStateMachine.
    Its start, frame and stop methods let another loop drive it, as the web version does.
    The window, input and drawing stay on the main thread while jobs run on the TaskRunner.
"""

from __future__ import annotations

import logging

import pygame

from aog.app.app_config import LaunchOptions
from aog.app.app_services import AppServices
from aog.app.smoke_test_driver import SmokeTestDriver
from aog.audio.audio_service_factory import AudioServiceFactory
from aog.audio.constants import MIXER_BUFFER
from aog.audio.effects import BaseEffectsPlayer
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
        self.start(TaskRunner(), pygame.SCALED | pygame.RESIZABLE)
        clock = pygame.time.Clock()
        try:
            while self.frame(clock.tick(FPS) / 1000):
                pass
            logger.info("main loop finished")
        finally:
            self.stop()

    def start(
        self,
        runner: TaskRunner,
        flags: int,
        mixer_buffer: int = MIXER_BUFFER,
        effects: BaseEffectsPlayer | None = None,
    ) -> None:
        """Open the window, build the services and enter the first screen."""
        AudioServiceFactory.configure_mixer(mixer_buffer)
        pygame.init()
        pygame.display.set_caption(WINDOW_TITLE)
        self._screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT), flags)
        pygame.key.set_repeat(*KEY_REPEAT)
        fonts = FontBook()
        # Automatic test runs must not depend on the player's own settings.
        store = SettingsStore() if self._options.testing else SettingsStore(
            SettingsRepository(), runner
        )
        self._services = AppServices(
            runner=runner,
            bus=EventBus(),
            fonts=fonts,
            theme=UiTheme.build(fonts),
            saves=SaveRepository(),
            options=self._options,
            audio=AudioServiceFactory.create(
                runner, enabled=not self._options.testing, effects=effects
            ),
            settings=store,
        )
        self._machine = GameStateMachine()
        self._machine.change(StateFactory(self._services, self._machine).boot())
        self._smoke = SmokeTestDriver(self._options) if self._options.testing else None

    def frame(self, elapsed: float) -> bool:
        """Play one frame; False once the game is over."""
        if not self._machine.running:
            return False
        services, smoke = self._services, self._smoke
        self._machine.apply_pending()
        state = self._machine.current
        dt = min(elapsed, MAX_FRAME_TIME)
        services.bus.drain_pending()
        services.audio.update(dt)
        if smoke is not None:
            smoke.before_frame(state)
        for event in pygame.event.get():
            state.handle_event(event)
        state.update(dt)
        state.draw(self._screen)
        pygame.display.flip()
        return smoke is None or not smoke.after_frame(state, self._screen)

    def suspend(self) -> None:
        """Let the screen store its run, because the game may never get another frame."""
        if self._machine.running and self._machine.current is not None:
            self._machine.current.suspend()

    def stop(self) -> None:
        """Finish pending saves and close the window."""
        self._services.settings.save()
        self._services.audio.shutdown()
        self._services.runner.shutdown(wait=True)
        pygame.quit()
