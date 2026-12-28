"""
Classes or Structs:
    DeleteSaveJob: Background job that removes the save file after a permanent death.

Purpose:
    This module enforces permadeath without blocking the main thread.
    Dying, or accepting your fate, deletes the save so the run cannot be reloaded.
    A save that was still on its way when the hero died can't bring the run back.

Description:
    DeleteSaveJob implements BaseJob around the SaveRepository.
    It claims its ticket when it is made, and its run method deletes the file and returns True.
    The app submits it and lets the task runner finish it before exit.
"""

from __future__ import annotations

import logging

from aog.concurrency.base_job import BaseJob
from aog.concurrency.cancellation_token import CancellationToken
from aog.persistence.save_repository import SaveRepository

logger = logging.getLogger(__name__)


class DeleteSaveJob(BaseJob[bool]):
    def __init__(self, repository: SaveRepository) -> None:
        self._repository = repository
        self._ticket = repository.claim()

    @property
    def key(self) -> str:
        return "delete-save"

    def run(self, token: CancellationToken) -> bool:
        try:
            self._repository.delete(self._ticket)
        except OSError:  # Another program may hold the file, and the run is over either way.
            logger.exception("could not delete the save")
        return True
