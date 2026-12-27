"""
Classes or Structs:
    LoadGameJob: Background job that reads the save and replays it into a timeline.

Purpose:
    This module keeps loading, which replays every command since the start of the run, off the main
    thread.
    Long runs can take a while to replay, and the loading screen keeps animating meanwhile.
    The timeline it builds is not live until the main thread adopts it.

Description:
    LoadGameJob implements BaseJob using the SaveRepository and TimelineSerializer.
    It returns None when there is no usable save.
    Replay uses only the seed and records, so the result is identical on any thread.
"""

from __future__ import annotations

from aog.concurrency.base_job import BaseJob
from aog.concurrency.cancellation_token import CancellationToken
from aog.persistence.save_repository import SaveRepository
from aog.persistence.timeline_serializer import TimelineSerializer
from aog.timeline.timeline import Timeline


class LoadGameJob(BaseJob["Timeline | None"]):
    def __init__(self, repository: SaveRepository, serializer: TimelineSerializer) -> None:
        self._repository = repository
        self._serializer = serializer

    @property
    def key(self) -> str:
        return "load-game"

    def run(self, token: CancellationToken) -> Timeline | None:
        record = self._repository.read()
        return None if record is None else self._serializer.restore(record)
