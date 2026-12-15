"""
Classes or Structs:
    ClassSelectState: Screen for choosing Warrior or Rogue before a new run.

Purpose:
    This module lets the player pick a class with full information.
    Each card shows the class figure, its attributes, its starting numbers and its gear.
    Escape goes back to the title screen.

Description:
    ClassSelectState builds a temporary player with PlayerFactory to compute starting stats.
    Cards are chosen with Left and Right, Enter or the mouse.
    Choosing a class moves to the loading screen through the StateFactoryProtocol.
"""

from __future__ import annotations

import pygame

from aog.app.app_services import AppServices
from aog.content.constants import STAT_NAMES, STATS
from aog.factories.player_factory import PlayerFactory
from aog.input.constants import MENU_CONFIRM_KEYS
from aog.rendering.constants import GOLD, GREY, SCREEN_HEIGHT, SCREEN_WIDTH, WHITE
from aog.states.base_game_state import BaseGameState
from aog.states.constants import HEADING_FONT, MENU_BACKGROUND, OPTION_FONT, SMALL_FONT
from aog.states.game_state_machine import GameStateMachine
from aog.states.state_factory_protocol import StateFactoryProtocol

FIGURE_SIZE = 192
HINT = "Left/Right to choose, Enter to start, Esc to go back"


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
        self._cards: list[pygame.Rect] = []
        self._rows = {key: self._rows_for(key) for key in self.keys}

    def _rows_for(self, key: str) -> list[str]:
        assets = self._services.assets
        template = assets.content.classes[key]
        d = assets.rules.stats.derive(PlayerFactory(assets.content).create(key))
        damage = f"Damage {d.phys_min}-{d.phys_max}" + (
            f" +{d.elemental} elemental" if d.elemental else ""
        )
        return (
            [f"{STAT_NAMES[s]} {template.stats[s]}" for s in STATS]
            + [f"Health {d.max_hp}", damage, f"Crit {d.crit}%   Dodge {d.dodge}%", "Starting gear:"]
            + ["   " + assets.content.item(g).name for g in template.gear.values()]
        )

    def handle_event(self, event: pygame.event.Event) -> None:
        if event.type == pygame.QUIT:
            self._machine.quit()
        elif event.type == pygame.MOUSEMOTION:
            for i, rect in enumerate(self._cards):
                if rect.collidepoint(event.pos):
                    self.selected = i
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for i, rect in enumerate(self._cards):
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
        """Nothing animates on this screen."""

    def draw(self, screen: pygame.Surface) -> None:
        fonts, content = self._services.fonts, self._services.assets.content
        screen.fill(MENU_BACKGROUND)
        heading = fonts.get(HEADING_FONT).render("Choose your class", True, GOLD)
        screen.blit(heading, (SCREEN_WIDTH // 2 - heading.get_width() // 2, 50))
        self._cards = []
        for i, key in enumerate(self.keys):
            template, chosen = content.classes[key], i == self.selected
            card = pygame.Rect(SCREEN_WIDTH // 2 - 530 + i * 540, 130, 520, 500)
            self._cards.append(card)
            pygame.draw.rect(screen, (0, 0, 0), card.inflate(6, 6))
            pygame.draw.rect(screen, (44, 36, 54) if chosen else (28, 22, 34), card)
            pygame.draw.rect(screen, GOLD if chosen else (90, 78, 100), card, 3)
            name = fonts.get(OPTION_FONT).render(template.name, True, GOLD if chosen else WHITE)
            screen.blit(name, (card.centerx - name.get_width() // 2, card.y + 18))
            figure = self._services.assets.atlas.figure(
                dict(template.gear), template.tunic, FIGURE_SIZE
            )
            screen.blit(figure, (card.centerx - FIGURE_SIZE // 2, card.y + 60))
            blurb = fonts.get(SMALL_FONT).render(template.blurb, True, GREY)
            screen.blit(blurb, (card.centerx - blurb.get_width() // 2, card.y + 262))
            for j, row in enumerate(self._rows[key]):
                image = fonts.get(SMALL_FONT).render(
                    row, True, GREY if row == "Starting gear:" else WHITE
                )
                screen.blit(image, (card.x + 40 + (j // 7) * 240, card.y + 300 + (j % 7) * 26))
        hint = fonts.get(SMALL_FONT).render(HINT, True, GREY)
        screen.blit(hint, (SCREEN_WIDTH // 2 - hint.get_width() // 2, SCREEN_HEIGHT - 50))
