"""
Classes or Structs:
    StateFactoryProtocol: Creates each game screen on demand.

Purpose:
    This module lets screens move to other screens without importing them.
    The title screen leads to class selection, which leads to loading, which leads to play.
    Importing each other directly would create circular imports.

Description:
    StateFactoryProtocol is a typing Protocol with one method per screen.
    StateFactory in this package implements it as an Abstract Factory.
    Screens receive it through their constructors.
"""

from __future__ import annotations

from typing import Protocol

from aog.content.character_choice import CharacterChoice
from aog.states.base_game_state import BaseGameState
from aog.timeline.timeline import Timeline


class StateFactoryProtocol(Protocol):
    def title(self) -> BaseGameState: ...

    def character_select(self, seed: int | None) -> BaseGameState: ...

    def new_game(self, seed: int | None, choice: CharacterChoice) -> BaseGameState: ...

    def load_game(self) -> BaseGameState: ...

    def playing(self, timeline: Timeline) -> BaseGameState: ...
