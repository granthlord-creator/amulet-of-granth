"""
Classes or Structs:
    FutureSimulator: Replays waiting turns on a throwaway copy of the world.

Purpose:
    This module shows the player exactly what will happen if they wait.
    Because the rules are deterministic, the copy rolls the same dice the real world will.
    It never touches the live world, so it is safe on a worker thread.

Description:
    FutureSimulator runs WaitCommand on the given world copy once per requested turn.
    After each turn it records monster positions and the player's health in a PeekFrame.
    It checks the CancellationToken between turns so stale peeks stop early.
"""

from __future__ import annotations

from aog.commands.wait_command import WaitCommand
from aog.concurrency.cancellation_token import CancellationToken
from aog.ecs.world import World
from aog.systems.game_rules import GameRules
from aog.timeline.future_preview import FuturePreview, PeekFrame


class FutureSimulator:
    def __init__(self, rules: GameRules) -> None:
        self._rules = rules

    def simulate(
        self,
        world_copy: World,
        turns: int,
        revision: int = 0,
        token: CancellationToken | None = None,
    ) -> FuturePreview:
        frames: list[PeekFrame] = []
        for _ in range(turns):
            if token is not None and token.is_cancelled():
                break
            if WaitCommand().execute(world_copy, self._rules) is None:
                break
            player = world_copy.player
            frames.append(
                PeekFrame(
                    positions=tuple(
                        (m.eid, m.position.x, m.position.y) for m in world_copy.monsters()
                    ),
                    player_hp=player.health.hp,
                    player_alive=player.alive,
                )
            )
        return FuturePreview(revision, turns, tuple(frames))
