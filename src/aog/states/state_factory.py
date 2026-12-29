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
    It also builds the practice and debug screens and runs on the main thread when a screen changes.
"""

from __future__ import annotations

from aog.app.app_services import AppServices
from aog.content.character_choice import CharacterChoice
from aog.content.practice_plan import PracticePlan
from aog.content.ready_hero import ReadyHero
from aog.states.base_game_state import BaseGameState
from aog.states.boot_state import BootState
from aog.states.character_select_state import CharacterSelectState
from aog.states.debug.crypt_hero_state import CryptHeroState
from aog.states.debug.crypt_loading_state import CryptLoadingState
from aog.states.debug.debug_character_select_state import DebugCharacterSelectState
from aog.states.debug.debug_loading_state import DebugLoadingState
from aog.states.debug.debug_playing_state import DebugPlayingState
from aog.states.game_state_machine import GameStateMachine
from aog.states.loading_state import LoadingState
from aog.states.playing.playing_state import PlayingState
from aog.states.practice import PracticeLoadingState, PracticePlayingState
from aog.states.title_state import TitleState
from aog.timeline.timeline import Timeline
from aog.world.exploration_memory import ExplorationMemory


class StateFactory:
    def __init__(self, services: AppServices, machine: GameStateMachine) -> None:
        self._services = services
        self._machine = machine

    def boot(self) -> BaseGameState:
        return BootState(self._services, self._machine, self)

    def title(self) -> BaseGameState:
        return TitleState(self._services, self._machine, self)

    def character_select(self, seed: int | None) -> BaseGameState:
        return CharacterSelectState(self._services, self._machine, self, seed)

    def new_game(self, seed: int | None, choice: CharacterChoice) -> BaseGameState:
        return LoadingState(self._services, self._machine, self, seed, choice)

    def load_game(self) -> BaseGameState:
        return LoadingState(self._services, self._machine, self)

    def playing(
        self, timeline: Timeline, exploration: ExplorationMemory | None = None
    ) -> BaseGameState:
        return PlayingState(self._services, self._machine, self, timeline, exploration)

    def debug_arena(self) -> BaseGameState:
        return DebugCharacterSelectState(self._services, self._machine, self, None)

    def debug_loading(self, choice: CharacterChoice) -> BaseGameState:
        return DebugLoadingState(self._services, self._machine, self, choice)

    def debug_playing(self, timeline: Timeline, tools: bool = True) -> BaseGameState:
        return DebugPlayingState(self._services, self._machine, self, timeline, tools=tools)

    def crypt_heroes(self) -> BaseGameState:
        return CryptHeroState(self._services, self._machine, self)

    def crypt_loading(self, hero: ReadyHero) -> BaseGameState:
        return CryptLoadingState(self._services, self._machine, self, hero)

    def practice(self, first_run: bool) -> BaseGameState:
        return PracticeLoadingState(self._services, self._machine, self, first_run)

    def practice_playing(
        self, timeline: Timeline, plan: PracticePlan, first_run: bool
    ) -> BaseGameState:
        return PracticePlayingState(
            self._services, self._machine, self, timeline, plan, first_run
        )
