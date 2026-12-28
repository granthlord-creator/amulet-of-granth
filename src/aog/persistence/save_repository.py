"""
Classes or Structs:
    SaveRepository: Reads, writes and deletes the save file on disk.

Purpose:
    This module is the only code that touches the save file.
    Writes fill a temporary file first and then replace the save, so a crash never leaves half a
    save.
    The save folder can be redirected with the GRANTH_SAVE_DIR environment variable.

Description:
    SaveRepository uses pathlib for every file operation.
    Jobs claim a ticket on the main thread, and a job with an older ticket than the last is skipped.
    Invalid or old saves are reported as missing instead of raising.
"""

from __future__ import annotations

import json
import logging
import os
import threading
from pathlib import Path

from aog.content.character_choice import CharacterChoice
from aog.persistence.save_record import SAVE_VERSION, SaveRecord
from aog.persistence.save_summary import SaveSummary

logger = logging.getLogger(__name__)

SAVE_DIR_ENV = "GRANTH_SAVE_DIR"
SAVE_FILE = "save.json"


class SaveRepository:
    def __init__(self, path: Path | None = None) -> None:
        self._path = path or self.default_path()
        self._lock = threading.Lock()
        self._claimed = 0
        self._latest = 0

    @staticmethod
    def default_path() -> Path:
        base = os.environ.get(SAVE_DIR_ENV)
        return Path(base) / SAVE_FILE if base else Path.home() / ".amulet_of_granth" / SAVE_FILE

    @property
    def path(self) -> Path:
        return self._path

    def claim(self) -> int:
        """A ticket for a write or delete, so a slow old job can't undo a newer one."""
        with self._lock:
            self._claimed += 1
            return self._claimed

    def _is_outdated(self, ticket: int | None) -> bool:
        if ticket is None:
            return False
        if ticket < self._latest:
            return True
        self._latest = ticket
        return False

    def write(self, record: SaveRecord, ticket: int | None = None) -> None:
        text = record.to_json()
        with self._lock:
            if self._is_outdated(ticket):
                return
            self._path.parent.mkdir(parents=True, exist_ok=True)
            temporary = self._path.with_suffix(".tmp")
            with temporary.open("w", encoding="utf-8") as file:
                file.write(text)
                file.flush()
                os.fsync(file.fileno())
            temporary.replace(self._path)
        logger.info("saved run to %s", self._path)

    def read(self) -> SaveRecord | None:
        with self._lock:
            if not self._path.exists():
                return None
            try:
                return SaveRecord.from_json(self._path.read_text(encoding="utf-8"))
            except (ValueError, KeyError, TypeError):
                logger.warning("ignoring unreadable save at %s", self._path)
                return None

    def summary(self) -> SaveSummary | None:
        """Who is waiting in the save, or None when there is nothing to continue."""
        record = self.read()
        if record is None:
            return None
        choice = CharacterChoice(
            record.class_key, record.race_key, record.sands_revive, record.hero_name
        )
        return SaveSummary(choice, record.level, record.floor)

    def has_valid_save(self) -> bool:
        return self.summary() is not None

    def delete(self, ticket: int | None = None) -> None:
        with self._lock:
            if self._is_outdated(ticket):
                return
            self._path.unlink(missing_ok=True)
