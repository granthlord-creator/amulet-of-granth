"""
Classes or Structs:
    CharacterSelectState: Screen for choosing a race and a class before a new run.

Purpose:
    This module lets the player build a hero from any race and any class.
    Two lists sit side by side and a preview shows exactly what the pairing starts with.
    Escape goes back to the title screen.

Description:
    CharacterSelectState is a State of the GameStateMachine with one active list at a time.
    Up and Down move in a list, Left, Right or Tab switch lists, and Enter or Begin starts the run.
    Starting hands a CharacterChoice to the loading screen through the StateFactoryProtocol.
"""

from __future__ import annotations

import pygame

from aog.app.app_services import AppServices
from aog.content.character_choice import CharacterChoice
from aog.input.constants import MENU_CONFIRM_KEYS
from aog.rendering.constants import CYAN, GOLD, GREY, SCREEN_HEIGHT, SCREEN_WIDTH, WHITE
from aog.states.base_game_state import BaseGameState
from aog.states.constants import MENU_BACKGROUND
from aog.states.game_state_machine import GameStateMachine
from aog.states.state_factory_protocol import StateFactoryProtocol
from aog.ui.character_preview_panel import CharacterPreviewPanel

LIST_TOP = 110
ROW = 44
COLUMN_X = (40, 300)
COLUMN_W = 240
PREVIEW = pygame.Rect(570, 90, 680, 560)
BEGIN = pygame.Rect(SCREEN_WIDTH - 250, SCREEN_HEIGHT - 58, 200, 44)
HINT = "Up/Down: choose   Left/Right or Tab: switch list   Enter: begin   Esc: back"


class CharacterSelectState(BaseGameState):
    def __init__(
        self,
        services: AppServices,
        machine: GameStateMachine,
        states: StateFactoryProtocol,
        seed: int | None,
    ) -> None:
        self._services = services
        self._machine = machine
        self._states = states
        self._seed = seed
        content = services.assets.content
        self.lists: tuple[list[str], list[str]] = (list(content.races), list(content.classes))
        self.selected = [0, 0]
        self.column = 0
        assets = services.assets
        self._preview = CharacterPreviewPanel(
            services.text, assets.content, assets.rules, assets.atlas
        )

    @property
    def choice(self) -> CharacterChoice:
        races, classes = self.lists
        return CharacterChoice(classes[self.selected[1]], races[self.selected[0]])

    def _row_rect(self, column: int, index: int) -> pygame.Rect:
        return pygame.Rect(COLUMN_X[column], LIST_TOP + index * ROW, COLUMN_W, ROW - 6)

    def _hit(self, pos: tuple[int, int]) -> tuple[int, int] | None:
        for column, keys in enumerate(self.lists):
            for index in range(len(keys)):
                if self._row_rect(column, index).collidepoint(pos):
                    return column, index
        return None

    def handle_event(self, event: pygame.event.Event) -> None:
        if event.type == pygame.QUIT:
            self._machine.quit()
        elif event.type in (pygame.MOUSEMOTION, pygame.MOUSEBUTTONDOWN):
            hit = self._hit(event.pos)
            clicked = event.type == pygame.MOUSEBUTTONDOWN and event.button == 1
            if hit is not None and (clicked or event.type == pygame.MOUSEMOTION):
                self.column, self.selected[hit[0]] = hit[0], hit[1]
            if clicked and BEGIN.collidepoint(event.pos):
                self.begin()
        elif event.type == pygame.KEYDOWN:
            self._on_key(event.key)

    def _on_key(self, key: int) -> None:
        size = len(self.lists[self.column])
        if key in (pygame.K_UP, pygame.K_w):
            self.selected[self.column] = (self.selected[self.column] - 1) % size
        elif key in (pygame.K_DOWN, pygame.K_s):
            self.selected[self.column] = (self.selected[self.column] + 1) % size
        elif key in (pygame.K_LEFT, pygame.K_RIGHT, pygame.K_a, pygame.K_d, pygame.K_TAB):
            self.column = 1 - self.column
        elif key in MENU_CONFIRM_KEYS:
            self.begin()
        elif key == pygame.K_ESCAPE:
            self._machine.change(self._states.title())

    def begin(self) -> None:
        self._machine.change(self._states.new_game(self._seed, self.choice))

    def update(self, dt: float) -> None:
        """Nothing animates on this screen."""

    def draw(self, screen: pygame.Surface) -> None:
        text, content = self._services.text, self._services.assets.content
        screen.fill(MENU_BACKGROUND)
        text.draw(screen, "Create your hero", (SCREEN_WIDTH // 2, 24), GOLD, 48, center=True)
        for column, (title, keys) in enumerate(zip(("Race", "Class"), self.lists)):
            active = column == self.column
            text.draw(
                screen, title, (COLUMN_X[column], LIST_TOP - 36), CYAN if active else GREY, 26
            )
            for index, key in enumerate(keys):
                rect = self._row_rect(column, index)
                chosen = index == self.selected[column]
                fill = (52, 42, 62) if chosen else (28, 22, 34)
                pygame.draw.rect(screen, fill, rect)
                border = (CYAN if active else GOLD) if chosen else (70, 60, 80)
                pygame.draw.rect(screen, border, rect, 2)
                label = content.races[key].name if column == 0 else content.classes[key].name
                text.draw(screen, label, (rect.x + 14, rect.y + 6), GOLD if chosen else WHITE, 26)
        self._preview.draw(screen, PREVIEW, self.choice)
        pygame.draw.rect(screen, (60, 46, 20), BEGIN)
        pygame.draw.rect(screen, GOLD, BEGIN, 2)
        text.draw(screen, "Begin", (BEGIN.centerx, BEGIN.centery - 14), GOLD, 26, center=True)
        text.draw(screen, HINT, (40, SCREEN_HEIGHT - 46), GREY, 22)
