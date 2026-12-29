"""
Classes or Structs:
    ReadyHeroLoader: Reads the ready-made heroes from their data file.

Purpose:
    This module keeps test heroes out of the content that a real run uses.
    The normal game never loads them, so they cannot leak into it.
    New heroes can be added by editing one small JSON file.

Description:
    ReadyHeroLoader is a small Factory that turns JSON records into ReadyHero values.
    The file is tiny, so it is read on the main thread when the hero menu opens.
    A data folder can be injected, which is how tests would use their own heroes.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from aog.content.ready_hero import ReadyHero
from aog.factories.content_loader import DEFAULT_DATA_DIR

FILE_NAME = "crypt_heroes.json"


class ReadyHeroLoader:
    def __init__(self, data_dir: Path = DEFAULT_DATA_DIR) -> None:
        self._data_dir = data_dir

    def load(self) -> tuple[ReadyHero, ...]:
        records = json.loads((self._data_dir / FILE_NAME).read_text(encoding="utf-8"))
        return tuple(self.read(record) for record in records)

    @staticmethod
    def read(record: dict[str, Any]) -> ReadyHero:
        return ReadyHero(
            key=record["key"],
            title=record["title"],
            quality=record["quality"],
            desc=record["desc"],
            class_key=record["class"],
            race_key=record["race"],
            level_ups=dict(record["level_ups"]),
            gear=dict(record["gear"]),
            spare=dict(record.get("spare", {})),
            spells=tuple(record["spells"]),
            bag=tuple(record["bag"]),
        )
