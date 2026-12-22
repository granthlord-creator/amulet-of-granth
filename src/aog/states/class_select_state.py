"""
Classes or Structs:
    ClassSelectState: Screen for choosing Warrior or Rogue before a new run.

Purpose:
    This module lets the player pick a class with full information.
    Each card keeps class bonuses, level growth and starting gear in separate sections.
    Escape goes back to the title screen.

Description:
    ClassSelectState owns one ClassCard per class and only handles choosing between them.
    Cards are chosen with Left and Right, Enter or the mouse.
    Choosing a class moves to the loading screen through the StateFactoryProtocol.
"""

from __future__ import annotations

import pygame

from aog.app.app_services import AppServices
from aog.input.constants import MENU_CONFIRM_KEYS
from aog.rendering.constants import SCREEN_WIDTH
from aog.states.base_game_state import BaseGameState
from aog.states.game_state_machine import GameStateMachine
from aog.states.state_factory_protocol import StateFactoryProtocol
from aog.ui.class_card import SIZE, ClassCard
from aog.ui.theme.constants import BODY

CARD_TOP = 92
CARD_GAP = 24
HINTS = (("Left", ""), ("Right", "Choose"), ("Enter", "Start"), ("Esc", "Back"))
HINT_Y = 672


class ClassSelectState(BaseGameState):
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
        self.keys = list(content.classes)
        self.selected = 0
        self._cards = [ClassCard(services.theme, services.assets, key) for key in self.keys]
        self._rects = self._layout(len(self.keys))
        self._clock = 0.0

    @staticmethod
    def _layout(count: int) -> list[pygame.Rect]:
        total = count * SIZE[0] + (count - 1) * CARD_GAP
        left = SCREEN_WIDTH // 2 - total // 2
        return [
            pygame.Rect((left + i * (SIZE[0] + CARD_GAP), CARD_TOP), SIZE) for i in range(count)
        ]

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
                    self.choose(self.keys[i])
        elif event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_LEFT, pygame.K_a):
                self.selected = (self.selected - 1) % len(self.keys)
            elif event.key in (pygame.K_RIGHT, pygame.K_d):
                self.selected = (self.selected + 1) % len(self.keys)
            elif event.key in MENU_CONFIRM_KEYS:
                self.choose(self.keys[self.selected])
            elif event.key == pygame.K_ESCAPE:
                self._machine.change(self._states.title())

    def choose(self, class_key: str) -> None:
        self._machine.change(self._states.new_game(self._seed, class_key))

    def update(self, dt: float) -> None:
        self._clock += dt

    def draw(self, screen: pygame.Surface) -> None:
        theme = self._services.theme
        theme.backdrop.draw(screen, self._clock, dial=False)
        theme.headings.draw(screen, "Choose your class", SCREEN_WIDTH // 2, 30, 48)
        for i, (card, rect) in enumerate(zip(self._cards, self._rects)):
            card.draw(screen, rect, i == self.selected)
        self._draw_hints(screen)

    def _draw_hints(self, screen: pygame.Surface) -> None:
        keys, text = self._services.theme.keys, self._services.theme.text
        widths = [keys.width(k) + (text.fonts.width(h, 22) + 32 if h else 4) for k, h in HINTS]
        x = SCREEN_WIDTH // 2 - sum(widths) // 2
        for (key, label), width in zip(HINTS, widths):
            used = keys.draw(screen, key, (x, HINT_Y))
            text.draw(screen, label, (x + used + 8, HINT_Y + 5), BODY)
            x += width
