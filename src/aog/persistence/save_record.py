"""
Classes or Structs:
    SaveRecord: Frozen contents of a save file.

Purpose:
    This module defines exactly what a save file contains.
    A run is fully described by its seed, its race and class, and the commands and rewinds made.
    Sands, rewinds and the explored map are stored too, and a checkpoint makes loading quick.

Description:
    SaveRecord is a frozen slotted dataclass with to_json and from_json helpers.
    Command records are stored as tuples so the record stays immutable across threads.
    The version marks old saves, and the fingerprint tells whether a run came back unchanged.
"""

from __future__ import annotations

import json
from dataclasses import astuple, dataclass, field

from aog.content.character_choice import DEFAULT_RACE
from aog.persistence.exploration_codec import ExploredRow
from aog.persistence.world_codec import SavedCheckpoint

SAVE_VERSION = 44


@dataclass(frozen=True, slots=True)
class SaveRecord:
    seed: int
    class_key: str
    actions: tuple[tuple[str | int, ...], ...]
    sand: int
    dreams: int
    race_key: str = DEFAULT_RACE
    rewinds: int = 0
    version: int = SAVE_VERSION
    sands_revive: bool = False
    grains: int = 0
    boss_sand_spent: bool = False
    paid_floors: tuple[int, ...] = ()
    hero_name: str = ""
    level: int = 1
    floor: int = 1
    fingerprint: str = ""
    explored: tuple[ExploredRow, ...] = ()
    checkpoint: SavedCheckpoint | None = field(default=None, compare=False)

    def to_json(self) -> str:
        return json.dumps(
            {
                "version": self.version,
                "seed": self.seed,
                "cls": self.class_key,
                "actions": [list(a) for a in self.actions],
                "sand": self.sand,
                "dreams": self.dreams,
                "race": self.race_key,
                "rewinds": self.rewinds,
                "revive": self.sands_revive,
                "grains": self.grains,
                "boss_sand": self.boss_sand_spent,
                "paid_floors": self.paid_floors,
                "name": self.hero_name,
                "level": self.level,
                "floor": self.floor,
                "fingerprint": self.fingerprint,
                "explored": self.explored,
                "checkpoint": astuple(self.checkpoint) if self.checkpoint else None,
            }
        )

    @classmethod
    def from_json(cls, text: str) -> SaveRecord:
        data = json.loads(text)
        if data.get("version") != SAVE_VERSION:
            raise ValueError("old save format")
        actions = tuple(tuple(a) for a in data["actions"])
        explored = tuple(
            (*row, tuple((x, y) for x, y in spots)) for *row, spots in data.get("explored", ())
        )
        checkpoint = data.get("checkpoint")
        return cls(
            int(data["seed"]),
            str(data["cls"]),
            actions,
            int(data["sand"]),
            int(data["dreams"]),
            str(data.get("race", DEFAULT_RACE)),
            int(data.get("rewinds", 0)),
            sands_revive=bool(data.get("revive", False)),
            grains=int(data.get("grains", 0)),
            boss_sand_spent=bool(data.get("boss_sand", False)),
            paid_floors=tuple(int(floor) for floor in data.get("paid_floors", ())),
            hero_name=str(data.get("name", "")),
            level=int(data.get("level", 1)),
            floor=int(data.get("floor", 1)),
            fingerprint=str(data.get("fingerprint", "")),
            explored=explored,
            checkpoint=SavedCheckpoint(*checkpoint) if checkpoint else None,
        )
