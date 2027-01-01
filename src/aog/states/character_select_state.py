"""
Classes or Structs:
    CharacterSelectState: Screen where the player picks a race, a class and a name for a new run.

Purpose:
    This module lets the player build a hero before starting a run.
    Any race can be paired with any class, so the two lists are chosen separately.
    The preview beside them shows what each choice gives and what comes out together.

Description:
    CharacterSelectState is a concrete State with one highlighted row per list and a NameField.
    CharacterPreviewPanel explains the choice, and the UiTheme draws lists, keys and backdrop.
    Confirming moves the GameStateMachine to the loading screen with a CharacterChoice.
"""

from __future__ import annotations

import pygame

from aog.app.app_services import AppServices
from aog.content.character_choice import CharacterChoice
from aog.input.constants import CONFIRM_KEYS, MENU_CONFIRM_KEYS
from aog.rendering.constants import SCREEN_HEIGHT, SCREEN_WIDTH
from aog.states.base_game_state import BaseGameState
from aog.states.game_state_machine import GameStateMachine
from aog.states.state_factory_protocol import StateFactoryProtocol
from aog.ui.character_preview_panel import CharacterPreviewPanel
from aog.ui.name_field import NameField
from aog.ui.section_frame import SectionFrame
from aog.ui.theme.close_button import CloseButton
from aog.ui.theme.constants import (
    BODY,
    BRASS,
    BRASS_LIGHT,
    GLASS_EDGE,
    LOSS,
    MUTED,
    SOURCE_COLORS,
)

LIST_TOP = 122
ROW = 44
COLUMN_X = (20, 212)
COLUMN_W = 180
TITLES = (("Race", "race"), ("Class", "class"))
DEATH_COLUMN = 2
DEATH_Y = 604
NAME_COLUMN = 3
NAME_BOX = pygame.Rect(20, 32, 372, 38)
FRAME_PAD, FRAME_HEAD = 5, 20
DEATH_NAMES = {"final": "Final death", "merciful": "Merciful"}
DEATH_HINTS = {
    "final": "Time Sands can't bring you back once you die.",
    "merciful": "Dying costs all your Time Sands, not the run.",
}
SCREEN = pygame.Rect(0, 0, SCREEN_WIDTH, SCREEN_HEIGHT).inflate(-28, -28)
PREVIEW = pygame.Rect(406, 84, 856, 572)
BEGIN = pygame.Rect(SCREEN_WIDTH - 218, 666, 200, 40)
HINT_Y = 674
HINTS = (("Up", ""), ("Down", "Choose"), ("Tab", "Next list"), ("Esc", "Back"))


class CharacterSelectState(BaseGameState):
    title = "Create your hero"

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
        self.lists: tuple[list[str], ...] = (
            list(content.races),
            list(content.classes),
            list(DEATH_NAMES),
        )
        self.selected = [0, 0, 0]
        self.column = 0
        self._preview = CharacterPreviewPanel(services.theme, services.assets)
        self.name_field = NameField(services.theme)
        self._frame = SectionFrame(services.theme)
        self._clock = 0.0

    @property
    def choice(self) -> CharacterChoice:
        race, klass, death = (keys[i] for keys, i in zip(self.lists, self.selected))
        return CharacterChoice(klass, race, death == "merciful", self.name_field.name)

    def _row_rect(self, column: int, index: int) -> pygame.Rect:
        if column == DEATH_COLUMN:
            return pygame.Rect(COLUMN_X[index], DEATH_Y, COLUMN_W, ROW - 6)
        return pygame.Rect(COLUMN_X[column], LIST_TOP + index * ROW, COLUMN_W, ROW - 6)

    def section(self, column: int) -> pygame.Rect:
        """The frame around all rows of one list, with room for its title."""
        rows = [self._row_rect(column, index) for index in range(len(self.lists[column]))]
        area = rows[0].unionall(rows[1:]).inflate(FRAME_PAD * 2, FRAME_PAD * 2)
        return pygame.Rect(area.x, area.y - FRAME_HEAD, area.w, area.h + FRAME_HEAD)

    def _hit(self, pos: tuple[int, int]) -> tuple[int, int] | None:
        for column, keys in enumerate(self.lists):
            for index in range(len(keys)):
                if self._row_rect(column, index).collidepoint(pos):
                    return column, index
        return None

    def handle_event(self, event: pygame.event.Event) -> None:
        if event.type == pygame.QUIT:
            self._machine.quit()
            return
        before = (self.column, *self.selected)
        self._on_input(CloseButton.as_escape(event, SCREEN))
        if (self.column, *self.selected) != before:
            self._services.sounds.move()

    def _on_input(self, event: pygame.event.Event) -> None:
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            hit = self._hit(event.pos)
            if hit is not None:
                self.column, self.selected[hit[0]] = hit[0], hit[1]
            elif NAME_BOX.collidepoint(event.pos):
                self.column = NAME_COLUMN
            elif BEGIN.collidepoint(event.pos):
                self._confirm()
        elif event.type == pygame.TEXTINPUT and self.column == NAME_COLUMN:
            self.name_field.type(event.text)
        elif event.type == pygame.KEYDOWN:
            self._on_key(event.key)

    def _on_key(self, key: int) -> None:
        if key == pygame.K_TAB:
            self.column = (self.column + 1) % (NAME_COLUMN + 1)
        elif key == pygame.K_ESCAPE:
            self._services.sounds.back()
            self._machine.change(self._states.title())
        elif self.column == NAME_COLUMN:
            self._on_name_key(key)
        else:
            self._on_list_key(key)

    def _on_name_key(self, key: int) -> None:
        """Letters arrive as text, so here they must not move through the lists."""
        if key == pygame.K_BACKSPACE:
            self.name_field.erase()
        elif key == pygame.K_DOWN:
            self.column = 0
        elif key in CONFIRM_KEYS:
            self._confirm()

    def _on_list_key(self, key: int) -> None:
        size = len(self.lists[self.column])
        if key in (pygame.K_UP, pygame.K_w):
            self.selected[self.column] = (self.selected[self.column] - 1) % size
        elif key in (pygame.K_DOWN, pygame.K_s):
            self.selected[self.column] = (self.selected[self.column] + 1) % size
        elif key in (pygame.K_LEFT, pygame.K_a):
            self.column = (self.column - 1) % len(self.lists)
        elif key in (pygame.K_RIGHT, pygame.K_d):
            self.column = (self.column + 1) % len(self.lists)
        elif key in MENU_CONFIRM_KEYS:
            self._confirm()

    def _confirm(self) -> None:
        self._services.sounds.press()
        self.begin()

    def begin(self) -> None:
        self._machine.change(self._states.new_game(self._seed, self.choice))

    def update(self, dt: float) -> None:
        self._clock += dt

    def draw(self, screen: pygame.Surface) -> None:
        theme, mouse = self._services.theme, pygame.mouse.get_pos()
        theme.backdrop.draw(screen, self._clock, dial=False)
        theme.headings.draw(screen, self.title, SCREEN_WIDTH // 2, 24, 48)
        self.name_field.draw(screen, NAME_BOX, self.column == NAME_COLUMN, self._clock)
        for column in range(DEATH_COLUMN):
            self._draw_list(screen, column, mouse)
        self._draw_death_choice(screen, mouse)
        self._preview.draw(screen, PREVIEW, self.choice)
        self._draw_hints(screen, mouse)
        CloseButton.draw(screen, SCREEN)

    def _draw_death_choice(self, screen: pygame.Surface, mouse: tuple[int, int]) -> None:
        text, frames = self._services.theme.text, self._services.theme.frames
        active, chosen = self.column == DEATH_COLUMN, self.selected[DEATH_COLUMN]
        middle = (COLUMN_X[0] + COLUMN_X[1] + COLUMN_W) // 2
        self._frame.draw(screen, self.section(DEATH_COLUMN), "Difficulty", LOSS, active)
        for index, key in enumerate(self.lists[DEATH_COLUMN]):
            rect, picked = self._row_rect(DEATH_COLUMN, index), index == chosen
            border = (LOSS if active else BRASS) if picked else GLASS_EDGE
            frames.slot(screen, rect, border, picked or bool(rect.collidepoint(mouse)))
            place = (rect.centerx, rect.y + 12)
            text.draw(screen, DEATH_NAMES[key], place, LOSS if picked else BODY, center=True)
        hint = DEATH_HINTS[self.lists[DEATH_COLUMN][chosen]]
        text.draw(screen, hint, (middle, DEATH_Y + 46), MUTED, center=True)

    def _draw_list(self, screen: pygame.Surface, column: int, mouse: tuple[int, int]) -> None:
        theme, content = self._services.theme, self._services.assets.content
        title, source = TITLES[column]
        active, color = column == self.column, SOURCE_COLORS[source]
        self._frame.draw(screen, self.section(column), title, color, active)
        table = content.races if column == 0 else content.classes
        for index, key in enumerate(self.lists[column]):
            rect = self._row_rect(column, index)
            chosen = index == self.selected[column]
            border = (color if active else BRASS) if chosen else GLASS_EDGE
            theme.frames.slot(screen, rect, border, chosen or bool(rect.collidepoint(mouse)))
            text_color = color if chosen else BODY
            theme.text.draw(
                screen, table[key].name, (rect.centerx, rect.y + 12), text_color, center=True
            )

    def _draw_hints(self, screen: pygame.Surface, mouse: tuple[int, int]) -> None:
        theme, x = self._services.theme, COLUMN_X[0]
        for key, label in HINTS:
            x += theme.keys.draw(screen, key, (x, HINT_Y)) + 6
            if label:
                x += theme.text.draw(screen, label, (x + 2, HINT_Y + 5), BODY) + 24
        theme.frames.slot(screen, BEGIN, BRASS_LIGHT, bool(BEGIN.collidepoint(mouse)))
        used = theme.keys.draw(screen, "Enter", (BEGIN.x + 28, BEGIN.y + 8))
        theme.text.draw(screen, "Begin", (BEGIN.x + used + 40, BEGIN.y + 13), BRASS_LIGHT)
