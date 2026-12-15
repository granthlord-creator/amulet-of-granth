"""
Classes or Structs:
    StateFactory: Builds every game screen with its shared services.

Purpose:
    This module is the one place that knows every concrete screen class.
    Screens ask it for the next screen instead of importing each other.
    That keeps the screens free of circular imports.

Description:
    StateFactory implements the Abstract Factory pattern behind StateFactoryProtocol.
    It injects the AppServices bundle and the GameStateMachine into each new screen.
    It runs on the main thread when a screen changes.
"""

from __future__ import annotations

from aog.app.app_services import AppServices
from aog.states.base_game_state import BaseGameState
from aog.states.boot_state import BootState
from aog.states.class_select_state import ClassSelectState
from aog.states.game_state_machine import GameStateMachine
from aog.states.loading_state import LoadingState
from aog.states.playing.playing_state import PlayingState
from aog.states.title_state import TitleState
from aog.timeline.timeline import Timeline


class StateFactory:
    def __init__(self, services: AppServices, machine: GameStateMachine) -> None:
        self._services = services
        self._machine = machine

    def boot(self) -> BaseGameState:
        return BootState(self._services, self._machine, self)

    def title(self) -> BaseGameState:
        return TitleState(self._services, self._machine, self)

    def class_select(self, seed: int | None) -> BaseGameState:
        return ClassSelectState(self._services, self._machine, self, seed)

    def new_game(self, seed: int | None, class_key: str) -> BaseGameState:
        return LoadingState(self._services, self._machine, self, seed, class_key)

    def load_game(self) -> BaseGameState:
        return LoadingState(self._services, self._machine, self)

    def playing(self, timeline: Timeline) -> BaseGameState:
        return PlayingState(self._services, self._machine, self, timeline)
