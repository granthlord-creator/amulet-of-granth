"""
Classes or Structs:
    StateFactoryProtocol: Creates each game screen on demand.

Purpose:
    This module lets screens move to other screens without importing them.
    The title screen leads to class selection, practice or the debug arena, then loading, then play.
    Importing each other directly would create circular imports.

Description:
    StateFactoryProtocol is a typing Protocol with one method per screen.
    StateFactory in this package implements it as an Abstract Factory.
    Screens receive it through their constructors.
"""

from __future__ import annotations

from typing import Protocol

from aog.content.character_choice import CharacterChoice
from aog.content.practice_plan import PracticePlan
from aog.content.ready_hero import ReadyHero
from aog.states.base_game_state import BaseGameState
from aog.timeline.timeline import Timeline
from aog.world.exploration_memory import ExplorationMemory


class StateFactoryProtocol(Protocol):
    def title(self) -> BaseGameState: ...

    def character_select(self, seed: int | None) -> BaseGameState: ...

    def new_game(self, seed: int | None, choice: CharacterChoice) -> BaseGameState: ...

    def load_game(self) -> BaseGameState: ...

    def playing(
        self, timeline: Timeline, exploration: ExplorationMemory | None = None
    ) -> BaseGameState: ...

    def debug_arena(self) -> BaseGameState: ...

    def debug_loading(self, choice: CharacterChoice) -> BaseGameState: ...

    def debug_playing(self, timeline: Timeline, tools: bool = True) -> BaseGameState: ...

    def crypt_heroes(self) -> BaseGameState: ...

    def crypt_loading(self, hero: ReadyHero) -> BaseGameState: ...

    def practice(self, first_run: bool) -> BaseGameState: ...

    def practice_playing(
        self, timeline: Timeline, plan: PracticePlan, first_run: bool
    ) -> BaseGameState: ...
