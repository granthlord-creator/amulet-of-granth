"""
Classes or Structs:
    CryptHeroState: Menu that offers the ready-made heroes for a visit to the Crypts.

Purpose:
    This module lets the player look at the Crypts without playing the Dungeon first.
    Three heroes with different gear show how the place feels at different strengths.
    Choosing one is a single click or key press.

Description:
    CryptHeroState is a concrete State of the game's State pattern, built around a MenuList.
    ReadyHeroLoader supplies the heroes, and the chosen one goes to the loading screen.
    Other screens are created through the StateFactoryProtocol.
"""

from __future__ import annotations

import pygame

from aog.app.app_services import AppServices
from aog.factories.ready_hero_loader import ReadyHeroLoader
from aog.rendering.constants import SCREEN_WIDTH
from aog.states.base_game_state import BaseGameState
from aog.states.constants import SAND_CYCLE
from aog.states.game_state_machine import GameStateMachine
from aog.states.state_factory_protocol import StateFactoryProtocol
from aog.states.turning_hourglass import TurningHourglass
from aog.ui.menu_list import MenuList
from aog.ui.theme.constants import BODY, MUTED

CENTER_X = SCREEN_WIDTH // 2
BACK = "Back"


class CryptHeroState(BaseGameState):
    def __init__(
        self, services: AppServices, machine: GameStateMachine, states: StateFactoryProtocol
    ) -> None:
        self._services = services
        self._machine = machine
        self._states = states
        self.heroes = {f"{h.title}: {h.quality.lower()}": h for h in ReadyHeroLoader().load()}
        self.menu = MenuList(services.theme, services.sounds, (*self.heroes, BACK))
        self._hourglass = TurningHourglass(services.theme)
        self._clock = 0.0

    def handle_event(self, event: pygame.event.Event) -> None:
        if event.type == pygame.QUIT:
            self._machine.quit()
        elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            self._machine.change(self._states.title())
        else:
            option = self.menu.handle_event(event)
            if option is not None:
                self.choose(option)

    def choose(self, option: str) -> None:
        hero = self.heroes.get(option)
        self._machine.change(
            self._states.title() if hero is None else self._states.crypt_loading(hero)
        )

    def update(self, dt: float) -> None:
        self._clock += dt

    def draw(self, screen: pygame.Surface) -> None:
        theme, clock = self._services.theme, self._clock
        theme.backdrop.draw(screen, clock)
        self._hourglass.draw(screen, (CENTER_X, 270), clock, SAND_CYCLE)
        theme.headings.draw(screen, "Explore the Crypts", CENTER_X, 50, 72)
        note = "You have just slain Grumhold. A visit is never saved."
        theme.text.draw(screen, note, (CENTER_X, 128), MUTED, 26, center=True)
        self.menu.draw(screen, CENTER_X, 424, clock)
        hero = self.heroes.get(self.menu.options[self.menu.selected])
        if hero is not None:
            theme.text.draw(screen, hero.desc, (CENTER_X, 622), BODY, 26, center=True)
