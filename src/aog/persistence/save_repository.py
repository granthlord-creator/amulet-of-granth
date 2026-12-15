"""
Classes or Structs:
    SaveRepository: Reads, writes and deletes the save file on disk.

Purpose:
    This module is the only code that touches the save file.
    Writes go to a temporary file first and then replace the save, so a crash never leaves half a
    save.
    The save folder can be redirected with the GRANTH_SAVE_DIR environment variable.

Description:
    SaveRepository uses pathlib for every file operation.
    A lock owned by the repository serialises writes and deletes from different worker jobs.
    Invalid or old saves are reported as missing instead of raising.
"""

from __future__ import annotations

import json
import logging
import os
import threading
from pathlib import Path

from aog.persistence.save_record import SAVE_VERSION, SaveRecord

logger = logging.getLogger(__name__)

SAVE_DIR_ENV = "GRANTH_SAVE_DIR"
SAVE_FILE = "save.json"


class SaveRepository:
    def __init__(self, path: Path | None = None) -> None:
        self._path = path or self.default_path()
        self._lock = threading.Lock()

    @staticmethod
    def default_path() -> Path:
        base = os.environ.get(SAVE_DIR_ENV)
        return Path(base) / SAVE_FILE if base else Path.home() / ".amulet_of_granth" / SAVE_FILE

    @property
    def path(self) -> Path:
        return self._path

    def write(self, record: SaveRecord) -> None:
        with self._lock:
            self._path.parent.mkdir(parents=True, exist_ok=True)
            temporary = self._path.with_suffix(".tmp")
            temporary.write_text(record.to_json(), encoding="utf-8")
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

    def has_valid_save(self) -> bool:
        with self._lock:
            if not self._path.exists():
                return False
            try:
                return (
                    json.loads(self._path.read_text(encoding="utf-8")).get("version")
                    == SAVE_VERSION
                )
            except ValueError:
                return False

    def delete(self) -> None:
        with self._lock:
            self._path.unlink(missing_ok=True)
