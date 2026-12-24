"""
Classes or Structs:
    SaveGameJob: Background job that writes a save record to disk.

Purpose:
    This module keeps disk writes off the main thread.
    The record is built on the main thread, so the job never touches live state.
    Pressing save or quitting never stutters the game.

Description:
    SaveGameJob implements BaseJob around an immutable SaveRecord and the SaveRepository.
    Its run method writes the file and returns True when done.
    The task runner waits for pending saves at shutdown so none are lost.
"""

from __future__ import annotations

from aog.concurrency.base_job import BaseJob
from aog.concurrency.cancellation_token import CancellationToken
from aog.persistence.save_record import SaveRecord
from aog.persistence.save_repository import SaveRepository


class SaveGameJob(BaseJob[bool]):
    def __init__(self, repository: SaveRepository, record: SaveRecord) -> None:
        self._repository = repository
        self._record = record

    @property
    def key(self) -> str:
        return "save-game"

    def run(self, token: CancellationToken) -> bool:
        self._repository.write(self._record)
        return True
