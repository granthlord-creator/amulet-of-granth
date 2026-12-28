"""
Classes or Structs:
    CheckSaveJob: Background job that reports whose run is waiting in the save.

Purpose:
    This module lets the title screen decide whether to offer Continue.
    Reading the file happens on a worker so the title screen draws at once.
    Old save formats are treated as no save.

Description:
    CheckSaveJob implements BaseJob around SaveRepository.summary.
    It returns a SaveSummary, or None without a usable save.
    The title state polls its handle each frame and adds the Continue option when there is one.
"""

from __future__ import annotations

from aog.concurrency.base_job import BaseJob
from aog.concurrency.cancellation_token import CancellationToken
from aog.persistence.save_repository import SaveRepository
from aog.persistence.save_summary import SaveSummary


class CheckSaveJob(BaseJob["SaveSummary | None"]):
    def __init__(self, repository: SaveRepository) -> None:
        self._repository = repository

    @property
    def key(self) -> str:
        return "check-save"

    def run(self, token: CancellationToken) -> SaveSummary | None:
        return self._repository.summary()
