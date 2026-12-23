"""
Classes or Structs:
    EchoScope: Context manager that lets the Echo stand in for the player for a moment.

Purpose:
    This module lets every existing rule about the player work for the Echo too.
    Attacks, spells and monster brains all ask the world for its player and what it can see.
    Swapping both for a moment avoids writing a second copy of those rules.

Description:
    EchoScope sets World.stand_in and World.visible on entry and puts the real ones back on exit.
    Sight that changed inside the scope is kept on the EchoState for next time.
    Normal log lines are muted inside the scope, because they would talk about the player.
"""

from __future__ import annotations

from types import TracebackType

from aog.ecs.echo_state import EchoState
from aog.ecs.world import World


class EchoScope:
    def __init__(self, world: World, echo: EchoState) -> None:
        self._world = world
        self._echo = echo
        self._real_sight = world.visible

    def __enter__(self) -> EchoState:
        self._real_sight = self._world.visible
        self._world.stand_in = self._echo.body
        self._world.visible = self._echo.visible
        return self._echo

    def __exit__(
        self,
        kind: type[BaseException] | None,
        error: BaseException | None,
        trace: TracebackType | None,
    ) -> None:
        self._echo.visible = self._world.visible
        self._world.visible = self._real_sight
        self._world.stand_in = None
