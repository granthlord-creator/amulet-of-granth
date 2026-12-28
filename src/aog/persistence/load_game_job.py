"""
Classes or Structs:
    LoadGameJob: Background job that reads the save and rebuilds the run.

Purpose:
    This module keeps loading off the main thread.
    A save without a usable checkpoint is replayed from the start, which can take a while.
    The timeline it builds is not live until the main thread adopts it.

Description:
    LoadGameJob implements BaseJob using the SaveRepository and TimelineSerializer.
    It returns None when there is no usable save.
    The result depends only on the record, so it is identical on any thread.
"""

from __future__ import annotations

from aog.concurrency.base_job import BaseJob
from aog.concurrency.cancellation_token import CancellationToken
from aog.persistence.exploration_codec import ExplorationCodec
from aog.persistence.loaded_run import LoadedRun
from aog.persistence.save_repository import SaveRepository
from aog.persistence.timeline_serializer import TimelineSerializer


class LoadGameJob(BaseJob["LoadedRun | None"]):
    def __init__(self, repository: SaveRepository, serializer: TimelineSerializer) -> None:
        self._repository = repository
        self._serializer = serializer

    @property
    def key(self) -> str:
        return "load-game"

    def run(self, token: CancellationToken) -> LoadedRun | None:
        record = self._repository.read()
        if record is None:
            return None
        exploration = ExplorationCodec.decode(record.explored)
        return LoadedRun(self._serializer.restore(record), exploration)
