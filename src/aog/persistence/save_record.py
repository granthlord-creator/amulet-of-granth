"""
Classes or Structs:
    SaveRecord: Frozen contents of a save file.

Purpose:
    This module defines exactly what a save file contains.
    A run is fully described by its seed, its race and class, and the commands and rewinds made.
    The Sands left, an open rewind and the rewind count are stored too, as they live outside the world.

Description:
    SaveRecord is a frozen slotted dataclass with to_json and from_json helpers.
    Command records are stored as tuples so the record stays immutable across threads.
    The version field lets old, incompatible saves be recognised and ignored.
"""

from __future__ import annotations

import json
from dataclasses import dataclass

from aog.content.character_choice import DEFAULT_RACE

SAVE_VERSION = 39


@dataclass(frozen=True, slots=True)
class SaveRecord:
    seed: int
    class_key: str
    actions: tuple[tuple[str | int, ...], ...]
    sand: int
    race_key: str = DEFAULT_RACE
    rewinds: int = 0
    version: int = SAVE_VERSION
    sands_revive: bool = False
    grains: int = 0

    def to_json(self) -> str:
        return json.dumps(
            {
                "version": self.version,
                "seed": self.seed,
                "cls": self.class_key,
                "actions": [list(a) for a in self.actions],
                "sand": self.sand,
                "race": self.race_key,
                "rewinds": self.rewinds,
                "revive": self.sands_revive,
                "grains": self.grains,
            }
        )

    @classmethod
    def from_json(cls, text: str) -> SaveRecord:
        data = json.loads(text)
        if data.get("version") != SAVE_VERSION:
            raise ValueError("old save format")
        actions = tuple(tuple(a) for a in data["actions"])
        return cls(
            int(data["seed"]),
            str(data["cls"]),
            actions,
            int(data["sand"]),
            str(data.get("race", DEFAULT_RACE)),
            int(data.get("rewinds", 0)),
            sands_revive=bool(data.get("revive", False)),
            grains=int(data.get("grains", 0)),
        )
