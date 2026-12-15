"""
Classes or Structs:
    SaveRecord: Frozen contents of a save file.

Purpose:
    This module defines exactly what a save file contains.
    A run is fully described by its seed, its class and the commands taken.
    The Sands of Time left are stored too because they live outside the world.

Description:
    SaveRecord is a frozen slotted dataclass with to_json and from_json helpers.
    Command records are stored as tuples so the record stays immutable across threads.
    The version field lets old, incompatible saves be recognised and ignored.
"""

from __future__ import annotations

import json
from dataclasses import dataclass

SAVE_VERSION = 4


@dataclass(frozen=True, slots=True)
class SaveRecord:
    seed: int
    class_key: str
    actions: tuple[tuple[str | int, ...], ...]
    sand: int
    version: int = SAVE_VERSION

    def to_json(self) -> str:
        return json.dumps(
            {
                "version": self.version,
                "seed": self.seed,
                "cls": self.class_key,
                "actions": [list(a) for a in self.actions],
                "sand": self.sand,
            }
        )

    @classmethod
    def from_json(cls, text: str) -> SaveRecord:
        data = json.loads(text)
        if data.get("version") != SAVE_VERSION:
            raise ValueError("old save format")
        actions = tuple(tuple(a) for a in data["actions"])
        return cls(int(data["seed"]), str(data["cls"]), actions, int(data["sand"]))
