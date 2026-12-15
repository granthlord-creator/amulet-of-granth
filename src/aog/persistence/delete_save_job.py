"""
Classes or Structs:
    DeleteSaveJob: Background job that removes the save file after a permanent death.

Purpose:
    This module enforces permadeath without blocking the main thread.
    Dying, or accepting your fate, deletes the save so the run cannot be reloaded.
    The repository's lock keeps it from racing with a save in flight.

Description:
    DeleteSaveJob implements BaseJob around the SaveRepository.
    Its run method deletes the file if it exists and returns True.
    The app submits it and lets the task runner finish it before exit.
"""

from __future__ import annotations

from aog.concurrency.base_job import BaseJob
from aog.concurrency.cancellation_token import CancellationToken
from aog.persistence.save_repository import SaveRepository


class DeleteSaveJob(BaseJob[bool]):
    def __init__(self, repository: SaveRepository) -> None:
        self._repository = repository

    @property
    def key(self) -> str:
        return "delete-save"

    def run(self, token: CancellationToken) -> bool:
        self._repository.delete()
        return True
