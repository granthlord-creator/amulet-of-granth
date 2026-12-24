"""
Classes or Structs:
    SaveSettingsJob: Background job that writes the settings file.

Purpose:
    This module keeps slow disks from freezing the picture.
    The settings are written when the player leaves the screen, not on every click.
    A failed write is logged, because losing a setting must never end a run.

Description:
    SaveSettingsJob is a BaseJob that receives a finished copy of the settings.
    It runs on a TaskRunner worker and only touches the SettingsRepository.
    The live settings are never read from the worker.
"""

from __future__ import annotations

import logging
from typing import Any

from aog.concurrency.base_job import BaseJob
from aog.concurrency.cancellation_token import CancellationToken
from aog.settings.settings_repository import SettingsRepository

logger = logging.getLogger(__name__)


class SaveSettingsJob(BaseJob[bool]):
    def __init__(self, repository: SettingsRepository, record: dict[str, Any]) -> None:
        self._repository = repository
        self._record = record

    @property
    def key(self) -> str:
        return "save-settings"

    def run(self, token: CancellationToken) -> bool:
        try:
            self._repository.write(self._record)
        except OSError:
            logger.exception("could not save the settings")
            return False
        return True
