"""
Classes or Structs:
    TitleState: The title screen with Continue, New Game, Debug Arena and Quit.

Purpose:
    This module greets the player and lets them start or resume a run.
    Continue only appears when a valid save exists, and Debug Arena opens an unsaved test room.
    Drifting sand and a bobbing title set the mood.

Description:
    TitleState checks for a save with a CheckSaveJob on a worker so the screen never stalls.
    Options are chosen with the arrow keys, Enter or the mouse.
    Choices move the GameStateMachine through the StateFactoryProtocol.
"""

from __future__ import annotations

import math

import pygame

from aog.app.app_services import AppServices
from aog.concurrency.task_handle import TaskHandle
from aog.input.constants import MENU_CONFIRM_KEYS
from aog.persistence.check_save_job import CheckSaveJob
from aog.rendering.constants import GOLD, GREY, SCREEN_HEIGHT, SCREEN_WIDTH, WHITE
from aog.states.base_game_state import BaseGameState
from aog.states.constants import MENU_BACKGROUND, OPTION_FONT, SAND_COLOR, SAND_GRAINS, TITLE_FONT
from aog.states.game_state_machine import GameStateMachine
from aog.states.state_factory_protocol import StateFactoryProtocol

SUBTITLE = "Rewind fate. Peek at doom. Die for real."
DEBUG_ARENA = "Debug Arena"


class TitleState(BaseGameState):
    def __init__(
        self, services: AppServices, machine: GameStateMachine, states: StateFactoryProtocol
    ) -> None:
        self._services = services
        self._machine = machine
        self._states = states
        self._check: TaskHandle[bool] | None = None
        self.options: list[str] = []
        self.selected = 0
        self._rects: list[pygame.Rect] = []
        self._clock = 0.0

    def enter(self) -> None:
        self._check = self._services.runner.submit(CheckSaveJob(self._services.saves))

    def handle_event(self, event: pygame.event.Event) -> None:
        if event.type == pygame.QUIT:
            self._machine.quit()
        elif event.type == pygame.MOUSEMOTION:
            for i, rect in enumerate(self._rects):
                if rect.collidepoint(event.pos):
                    self.selected = i
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for i, rect in enumerate(self._rects):
                if rect.collidepoint(event.pos):
                    self.choose(self.options[i])
        elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            self._machine.quit()
        elif event.type == pygame.KEYDOWN and self.options:
            if event.key in (pygame.K_UP, pygame.K_w):
                self.selected = (self.selected - 1) % len(self.options)
            elif event.key in (pygame.K_DOWN, pygame.K_s):
                self.selected = (self.selected + 1) % len(self.options)
            elif event.key in MENU_CONFIRM_KEYS:
                self.choose(self.options[self.selected])

    def choose(self, option: str) -> None:
        if option == "Continue":
            self._machine.change(self._states.load_game())
        elif option == "New Game":
            self._machine.change(self._states.character_select(None))
        elif option == DEBUG_ARENA:
            self._machine.change(self._states.debug_arena())
        else:
            self._machine.quit()

    def update(self, dt: float) -> None:
        self._clock += dt
        if self._check is not None and self._check.is_done():
            has_save = self._check.result()
            self._check = None
            self.options = (["Continue"] if has_save else []) + ["New Game", DEBUG_ARENA, "Quit"]

    def draw(self, screen: pygame.Surface) -> None:
        t, fonts = self._clock, self._services.fonts
        screen.fill(MENU_BACKGROUND)
        for i in range(SAND_GRAINS):
            x = (i * 97 + t * (20 + i % 7 * 6)) % SCREEN_WIDTH
            y = (i * 53 + t * (30 + i % 5 * 9)) % SCREEN_HEIGHT
            screen.fill(SAND_COLOR, (x, y, 2, 2))
        title = fonts.get(TITLE_FONT).render("The Amulet of Granth", True, GOLD)
        screen.blit(
            title, (SCREEN_WIDTH // 2 - title.get_width() // 2, 190 + math.sin(t * 1.5) * 4)
        )
        sub = fonts.get(OPTION_FONT).render(SUBTITLE, True, GREY)
        screen.blit(sub, (SCREEN_WIDTH // 2 - sub.get_width() // 2, 280))
        self._rects = []
        for i, option in enumerate(self.options):
            chosen = i == self.selected
            image = fonts.get(OPTION_FONT).render(
                ("> " if chosen else "  ") + option, True, WHITE if chosen else GREY
            )
            self._rects.append(screen.blit(image, (SCREEN_WIDTH // 2 - 90, 380 + i * 50)))
