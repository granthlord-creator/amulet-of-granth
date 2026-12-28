"""
Classes or Structs:
    SaveGameJob: Background job that writes a save record to disk.

Purpose:
    This module keeps disk writes off the main thread.
    The draft is copied on the main thread, so the job never touches live state.
    Pressing save or quitting never stutters the game.

Description:
    SaveGameJob implements BaseJob around an immutable SaveDraft and the SaveRepository.
    Its run method packs and writes the run, and returns False when that failed.
    The task runner waits for pending saves at shutdown so none are lost.
"""

from __future__ import annotations

import logging

from aog.concurrency.base_job import BaseJob
from aog.concurrency.cancellation_token import CancellationToken
from aog.persistence.save_draft import SaveDraft
from aog.persistence.save_repository import SaveRepository

logger = logging.getLogger(__name__)


class SaveGameJob(BaseJob[bool]):
    def __init__(self, repository: SaveRepository, draft: SaveDraft) -> None:
        self._repository = repository
        self._draft = draft
        self._ticket = repository.claim()

    @property
    def key(self) -> str:
        return "save-game"

    def run(self, token: CancellationToken) -> bool:
        try:
            self._repository.write(self._draft.finish(), self._ticket)
        except Exception:  # Nobody else would hear about it, and the player must know.
            logger.exception("could not save the run")
            return False
        return True
