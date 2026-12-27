"""
Classes or Structs:
    WorldSourceProtocol: Anything that can hand out the current world and game rules.

Purpose:
    This module lets effect classes read the live world without importing the game session.
    The world object is replaced on every rewind, so effects must always ask for the current one.
    Depending on a Protocol keeps the effects package free of import cycles.

Description:
    WorldSourceProtocol is a typing Protocol with world and rules properties.
    The playing state's GameSession satisfies it without inheriting from it.
    Feedback classes receive it through FeedbackContext.
"""

from __future__ import annotations

from typing import Protocol

from aog.ecs.world import World
from aog.systems.game_rules import GameRules


class WorldSourceProtocol(Protocol):
    @property
    def world(self) -> World: ...

    @property
    def rules(self) -> GameRules: ...
