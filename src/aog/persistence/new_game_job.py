"""
Classes or Structs:
    NewGameJob: Background job that generates a fresh run.

Purpose:
    This module builds a new world, including every floor of the first biome, off the main thread.
    Generating fifteen floors of terrain and monsters takes noticeable time.
    The loading screen keeps animating while it runs.

Description:
    NewGameJob implements BaseJob around the TimelineSerializer's new_timeline method.
    The seed fully determines the world, so thread timing cannot change the result.
    It returns a LoadedRun with an empty map that the main thread adopts as the live game.
"""

from __future__ import annotations

from aog.concurrency.base_job import BaseJob
from aog.concurrency.cancellation_token import CancellationToken
from aog.content.character_choice import CharacterChoice
from aog.persistence.loaded_run import LoadedRun
from aog.persistence.timeline_serializer import TimelineSerializer


class NewGameJob(BaseJob[LoadedRun]):
    def __init__(self, serializer: TimelineSerializer, seed: int, choice: CharacterChoice) -> None:
        self._serializer = serializer
        self._seed = seed
        self._choice = choice

    @property
    def key(self) -> str:
        return f"new-game-{self._seed}"

    def run(self, token: CancellationToken) -> LoadedRun:
        return LoadedRun(self._serializer.new_timeline(self._seed, self._choice))
