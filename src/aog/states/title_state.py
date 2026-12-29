"""
Classes or Structs:
    TitleState: The title screen with Continue, New Game, Practice, Debug Arena and Quit.

Purpose:
    This module greets the player and lets them start or resume a run.
    Continue only appears when a valid save exists, and New Game asks before it replaces one.
    A giant clock, falling sand and a turning hourglass show what the game is about.

Description:
    TitleState checks for a save with a CheckSaveJob on a worker so the screen never stalls.
    New Game also offers the practice floor once, and the settings remember the answer.
    Choices move the GameStateMachine through the StateFactoryProtocol.
"""

from __future__ import annotations

import math

import pygame

from aog.app.app_services import AppServices
from aog.concurrency.task_handle import TaskHandle
from aog.persistence.check_save_job import CheckSaveJob
from aog.persistence.save_summary import SaveSummary
from aog.rendering.constants import SCREEN_WIDTH
from aog.states.base_game_state import BaseGameState
from aog.states.constants import SAND_CYCLE
from aog.states.game_state_machine import GameStateMachine
from aog.states.state_factory_protocol import StateFactoryProtocol
from aog.states.turning_hourglass import TurningHourglass
from aog.ui.menu_list import MenuList
from aog.ui.new_game_warning import NewGameWarning
from aog.ui.practice_offer import LEARN, PracticeOffer
from aog.ui.settings.settings_screen import SettingsScreen
from aog.ui.theme.constants import MUTED

GAME_NAME = "The Amulet of Granth"
SUBTITLE = "Rewind fate. Foresee doom. Die for real."
CENTER_X = SCREEN_WIDTH // 2
MENU_TOP, FULL_MENU_TOP = 440, 418
CONTINUE, NEW_GAME, DEBUG_ARENA = "Continue", "New game", "Debug arena"
PRACTICE, CRYPTS, SETTINGS, QUIT = "Practice", "Explore the Crypts", "Settings", "Quit"
MENU = (NEW_GAME, PRACTICE, CRYPTS, SETTINGS, DEBUG_ARENA, QUIT)


class TitleState(BaseGameState):
    def __init__(
        self, services: AppServices, machine: GameStateMachine, states: StateFactoryProtocol
    ) -> None:
        self._services = services
        self._machine = machine
        self._states = states
        self._check: TaskHandle[SaveSummary | None] | None = None
        self._saved: SaveSummary | None = None
        self.menu = MenuList(services.theme, services.sounds)
        self.settings = SettingsScreen(
            services.theme, services.sounds, services.audio, services.settings, in_run=False
        )
        self.settings_open = False
        self.warning = NewGameWarning(services.theme, services.sounds)
        self.offer = PracticeOffer(services.theme, services.sounds)
        self._hourglass = TurningHourglass(services.theme)
        self._clock = 0.0

    def enter(self) -> None:
        self._check = self._services.runner.submit(CheckSaveJob(self._services.saves))

    def handle_event(self, event: pygame.event.Event) -> None:
        if self.settings_open and event.type != pygame.QUIT:
            self.settings_open = self.settings.handle_event(event)
            return
        if self.warning.is_open and event.type != pygame.QUIT:
            if self.warning.handle_event(event):
                self._new_hero()
            return
        if self.offer.is_open and event.type != pygame.QUIT:
            answer = self.offer.handle_event(event)
            if answer is not None:
                self._answer_offer(answer == LEARN)
            return
        escape = event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE
        if event.type == pygame.QUIT or escape:
            self._machine.quit()
            return
        option = self.menu.handle_event(event)
        if option is not None:
            self.choose(option)

    def choose(self, option: str) -> None:
        if option == CONTINUE:
            self._machine.change(self._states.load_game())
        elif option == NEW_GAME:
            if self._saved is not None:
                self.warning.ask(self._saved)
            else:
                self._new_hero()
        elif option == PRACTICE:
            self._machine.change(self._states.practice(first_run=False))
        elif option == CRYPTS:
            self._machine.change(self._states.crypt_heroes())
        elif option == SETTINGS:
            self.settings_open = True
        elif option == DEBUG_ARENA:
            self._machine.change(self._states.debug_arena())
        else:
            self._machine.quit()

    def _new_hero(self) -> None:
        """Make a hero, but offer the practice floor to somebody who was never asked."""
        if self._services.settings.settings.practice_offered:
            self._machine.change(self._states.character_select(None))
        else:
            self.offer.ask()

    def _answer_offer(self, learn: bool) -> None:
        store = self._services.settings
        store.settings.practice_offered = True
        store.changed()
        store.save()
        states = self._states
        self._machine.change(
            states.practice(first_run=True) if learn else states.character_select(None)
        )

    def update(self, dt: float) -> None:
        self._clock += dt
        if self._check is not None and self._check.is_done():
            self._saved = self._check.result()
            self._check = None
            self.menu.show(((CONTINUE,) if self._saved is not None else ()) + MENU)

    def draw(self, screen: pygame.Surface) -> None:
        theme, clock = self._services.theme, self._clock
        theme.backdrop.draw(screen, clock)
        self._hourglass.draw(screen, (CENTER_X, 306), clock, SAND_CYCLE)
        bob = round(math.sin(clock * 1.5) * 2) * 2
        theme.headings.draw(screen, GAME_NAME, CENTER_X, 50 + bob, 96)
        theme.text.draw(screen, SUBTITLE, (CENTER_X, 150), MUTED, 26, center=True)
        # With a saved run there is one row more, and Quit must stay on the screen.
        top = MENU_TOP if len(self.menu.options) <= len(MENU) else FULL_MENU_TOP
        self.menu.draw(screen, CENTER_X, top, clock)
        self.warning.draw(screen, self._services.assets.content, clock)
        self.offer.draw(screen, clock)
        if self.settings_open:
            self.settings.draw(screen)
