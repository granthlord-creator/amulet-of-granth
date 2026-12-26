"""
Classes or Structs:
    MonsterTemplate: Frozen stat block shared by every monster of one kind.

Purpose:
    This module describes a monster kind once so each spawned monster only stores its key.
    Speed, swing time, poison, bleed, element, tags, spells and behaviours come from here.
    It is the Flyweight that the monster factory and combat rules read from.

Description:
    MonsterTemplate is a frozen slotted dataclass filled from monsters json.
    Floor depth scaling is applied by MonsterFactory, not stored here.
    Defaults match a normal-speed monster with ordinary swings, no spells and a rusher's brain.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from aog.content.constants import PASTIMES
from aog.core.types import Color

NORMAL_SPEED = 10


@dataclass(frozen=True, slots=True)
class MonsterTemplate:
    key: str
    name: str
    hp: int
    attack: int
    defense: int
    blood: Color
    speed: int = NORMAL_SPEED
    attack_time: int = 100
    poison: int = 0
    bleed: int = 0
    poison_resist: int = 0
    desc: str = ""
    xp: int = 1
    element: str = ""
    tags: tuple[str, ...] = field(default=())
    spells: tuple[str, ...] = field(default=())
    cast_range: int = 6
    cast_chance: int = 60
    perception: int = 50
    behaviours: tuple[str, ...] = field(default=())
    retreat_range: int = 3
    brave_pack: int = 0
    shield: bool = False
    regeneration: int = 0
    laden_speed: int = 0
    boss: bool = False
    heavy: bool = False
    pastimes: tuple[str, ...] = field(default=PASTIMES)
    remains: str = ""
    lair: bool = False
    hoard: bool = False
    call: str = "bark"
