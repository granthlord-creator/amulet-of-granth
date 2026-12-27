"""
Classes or Structs:
    SettingsRepository: Reads and writes the settings file.

Purpose:
    This module keeps the player's settings between two visits.
    The file lies beside the save but apart from it, so deleting a run keeps the settings.
    An unreadable file is ignored instead of stopping the game.

Description:
    SettingsRepository implements the Repository pattern over one JSON file.
    Writing goes through a temporary file, so a crash never leaves half a file.
    A lock beside the path guards the file, because writing happens on a worker thread.
"""

from __future__ import annotations

import json
import logging
import threading
from pathlib import Path
from typing import Any

from aog.persistence.save_repository import SaveRepository

logger = logging.getLogger(__name__)

SETTINGS_FILE = "settings.json"


class SettingsRepository:
    def __init__(self, path: Path | None = None) -> None:
        self._path = path or SaveRepository.default_path().with_name(SETTINGS_FILE)
        self._lock = threading.Lock()

    def read(self) -> Any:
        with self._lock:
            try:
                return json.loads(self._path.read_text(encoding="utf-8"))
            except FileNotFoundError:
                return None
            except (OSError, ValueError):
                logger.warning("ignoring unreadable settings at %s", self._path)
                return None

    def write(self, record: dict[str, Any]) -> None:
        with self._lock:
            self._path.parent.mkdir(parents=True, exist_ok=True)
            temporary = self._path.with_suffix(".tmp")
            temporary.write_text(json.dumps(record, indent=1), encoding="utf-8")
            temporary.replace(self._path)
