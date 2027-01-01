"""
Classes or Structs:
    EchoMove: Enum of what the player did in a recorded turn.
    EchoTurn: Frozen recording of one rewound turn, with the player as they were before it.

Purpose:
    This module stores what an Echo has to replay after a rewind.
    Each turn remembers the player's place, gear and cooldowns, and what the turn did.
    That lets the Echo repeat a turn even though the real player has moved on.

Description:
    EchoTurn is a frozen slotted dataclass that acts as a small Memento of one turn.
    Recordings are kept in tuples, so world snapshots share them instead of copying them.
    Nobody may change the actor or the dictionaries inside, and EchoSystem copies them before use.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum

from aog.core.types import Point
from aog.ecs.entity import Entity


NOBODY = -1


class EchoMove(Enum):
    STEP = "step"
    STRIKE = "strike"
    ABILITY = "ability"
    SPELL = "spell"
    SHOT = "shot"
    REST = "rest"
    LEAVE = "leave"


@dataclass(frozen=True, slots=True)
class EchoTurn:
    move: EchoMove
    actor: Entity
    cost: int
    tile: Point
    key: str
    cooldowns: dict[str, int]
    counters: dict[str, int]
    source: Point | None = None
    # The enemy that was aimed at, who died in this turn, and what it did to the player's health.
    target: int = NOBODY
    slain: tuple[int, ...] = ()
    health: int = 0
    pain: int = 0
    # Where the player stood after the turn, and every enemy they saw in it.
    end: Point = (0, 0)
    seen: tuple[int, ...] = ()
