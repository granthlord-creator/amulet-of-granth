"""
Classes or Structs:
    BuildArenaJob: Background job that builds a debug arena run.

Purpose:
    This module creates the arena world off the main thread, like a new game.
    The window keeps drawing while the player and the room are set up.
    Nothing it builds is ever saved.

Description:
    BuildArenaJob implements BaseJob around ArenaTimelineFactory.create.
    It carries only the seed, the character choice and the shared immutable rules.
    The main thread adopts the returned Timeline as the live debug run.
"""

from __future__ import annotations

from aog.concurrency.base_job import BaseJob
from aog.concurrency.cancellation_token import CancellationToken
from aog.content.character_choice import CharacterChoice
from aog.states.debug.arena_timeline_factory import ArenaTimelineFactory
from aog.timeline.timeline import Timeline


class BuildArenaJob(BaseJob[Timeline]):
    def __init__(self, factory: ArenaTimelineFactory, seed: int, choice: CharacterChoice) -> None:
        self._factory = factory
        self._seed = seed
        self._choice = choice

    @property
    def key(self) -> str:
        return f"debug-arena-{self._seed}"

    def run(self, token: CancellationToken) -> Timeline:
        return self._factory.create(self._seed, self._choice)
