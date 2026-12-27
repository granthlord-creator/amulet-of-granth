"""
Classes or Structs:
    CheckSaveJob: Background job that reports whether a usable save exists.

Purpose:
    This module lets the title screen decide whether to offer Continue.
    Reading the file happens on a worker so the title screen draws at once.
    Old save formats are treated as no save.

Description:
    CheckSaveJob implements BaseJob around SaveRepository.has_valid_save.
    It returns a plain boolean.
    The title state polls its handle each frame and adds the Continue option when it is true.
"""

from __future__ import annotations

from aog.concurrency.base_job import BaseJob
from aog.concurrency.cancellation_token import CancellationToken
from aog.persistence.save_repository import SaveRepository


class CheckSaveJob(BaseJob[bool]):
    def __init__(self, repository: SaveRepository) -> None:
        self._repository = repository

    @property
    def key(self) -> str:
        return "check-save"

    def run(self, token: CancellationToken) -> bool:
        return self._repository.has_valid_save()
