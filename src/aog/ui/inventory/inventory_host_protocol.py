"""
Classes or Structs:
    InventoryHostProtocol: What the inventory screen needs from the game it is shown in.

Purpose:
    This module lets the inventory screen act on the game without importing the playing state.
    The screen must run commands, show short messages and start blink targeting.
    It must also read the current world and rules.

Description:
    InventoryHostProtocol is a typing Protocol satisfied by the playing state's PlayerController.
    The act method runs a command through the timeline and reports whether it worked.
    The flash method floats a short message over the player.
"""

from __future__ import annotations

from typing import Protocol

from aog.commands.base_command import BaseCommand
from aog.core.types import Color
from aog.ecs.world import World
from aog.systems.game_rules import GameRules


class InventoryHostProtocol(Protocol):
    @property
    def world(self) -> World: ...

    @property
    def rules(self) -> GameRules: ...

    def act(self, command: BaseCommand) -> bool: ...

    def flash(self, text: str, color: Color) -> None: ...

    def start_blink(self, bag_index: int) -> None: ...
