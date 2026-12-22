"""
Classes or Structs:
    DebugHostProtocol: What the debug panel may read and do in the running arena.

Purpose:
    This module keeps the debug panel independent of the playing screen's classes.
    The panel reads the world and rules and sends commands, and nothing else.
    Tests can drive the panel with a small fake host.

Description:
    DebugHostProtocol is a typing Protocol implemented by DebugController in the states package.
    act sends a free debug command through the game session so it is recorded on the timeline.
    Tile picking hands the next click in the game window to a pending spawn.
"""

from __future__ import annotations

from typing import Protocol

from aog.commands.base_command import BaseCommand
from aog.ecs.world import World
from aog.systems.game_rules import GameRules


class DebugHostProtocol(Protocol):
    @property
    def world(self) -> World: ...

    @property
    def rules(self) -> GameRules: ...

    @property
    def status(self) -> str: ...

    @property
    def picking(self) -> str | None: ...

    def act(self, command: BaseCommand) -> bool: ...

    def begin_pick(self, kind: str, depth: int) -> None: ...

    def cancel_pick(self) -> None: ...

    def refill_sand(self) -> None: ...
