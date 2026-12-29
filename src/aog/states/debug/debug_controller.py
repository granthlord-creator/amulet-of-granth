"""
Classes or Structs:
    PendingSpawn: Frozen monster kind waiting for a tile click.
    DebugController: Carries out the debug panel's requests in the running arena.

Purpose:
    This module is the bridge between the debug panel and the live game session.
    Every change goes through the PlayerController as a command, so it is recorded on the timeline.
    It also remembers a pending spawn until the tester clicks a tile in the game window.

Description:
    DebugController implements DebugHostProtocol for the panel, an Adapter over PlayerController.
    act reports a short status line naming the record tag and whether the command was accepted.
    Refilling the Sands of Time edits the Timeline directly, since sand is not part of the world.
"""

from __future__ import annotations

from dataclasses import dataclass

from aog.commands.base_command import BaseCommand
from aog.commands.debug.debug_spawn_command import DebugSpawnCommand
from aog.core.types import Point
from aog.ecs.world import World
from aog.states.playing.player_controller import PlayerController
from aog.systems.game_rules import GameRules


@dataclass(frozen=True, slots=True)
class PendingSpawn:
    kind: str


class DebugController:
    def __init__(self, controller: PlayerController) -> None:
        self._controller = controller
        self.pending: PendingSpawn | None = None
        self._status = ""

    @property
    def world(self) -> World:
        return self._controller.world

    @property
    def rules(self) -> GameRules:
        return self._controller.rules

    @property
    def status(self) -> str:
        return self._status

    @property
    def picking(self) -> str | None:
        return None if self.pending is None else self.pending.kind

    def act(self, command: BaseCommand) -> bool:
        accepted = self._controller.act(command)
        tag = command.to_record()[0]
        self._status = f"{tag}: {'done' if accepted else 'refused'}"
        return accepted

    def begin_pick(self, kind: str) -> None:
        self.pending = PendingSpawn(kind)
        self._status = f"Picking a tile for {kind}"

    def cancel_pick(self) -> None:
        self.pending = None
        self._status = "Pick cancelled"

    def pick_at(self, tile: Point) -> bool:
        """Spawn the pending monster on tile; the pick ends either way."""
        pending, self.pending = self.pending, None
        if pending is None:
            return False
        return self.act(DebugSpawnCommand(pending.kind, tile[0], tile[1]))

    def refill_sand(self) -> None:
        timeline = self._controller.session.timeline
        timeline.sand, timeline.dreams = timeline.max_sand, timeline.max_dreams
        timeline.revision += 1
        self._status = f"Time Sands: {timeline.sand}, Dream Sands: {timeline.dreams}"
