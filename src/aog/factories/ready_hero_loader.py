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

from aog.content.ready_hero import ReadyHero
from aog.factories.content_loader import DEFAULT_DATA_DIR

FILE_NAME = "crypt_heroes.json"


class ReadyHeroLoader:
    def __init__(self, data_dir: Path = DEFAULT_DATA_DIR) -> None:
        self._data_dir = data_dir

    def load(self) -> tuple[ReadyHero, ...]:
        records = json.loads((self._data_dir / FILE_NAME).read_text(encoding="utf-8"))
        return tuple(
            ReadyHero(
                key=r["key"],
                title=r["title"],
                quality=r["quality"],
                desc=r["desc"],
                class_key=r["class"],
                race_key=r["race"],
                level_ups=dict(r["level_ups"]),
                gear=dict(r["gear"]),
                spare=dict(r.get("spare", {})),
                spells=tuple(r["spells"]),
                bag=tuple(r["bag"]),
            )
            for r in records
        )
