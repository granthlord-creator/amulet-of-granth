"""
Classes or Structs:
    EchoState: The player's Echo on the current floor and the turns it still has to replay.

Purpose:
    This module holds the ghost that repeats the turns the player rewound.
    It lives in the world but outside the entity list, so it never blocks a tile.
    Being part of the world means that rewind, peek and replay all handle it for free.

Description:
    EchoState is a mutable slotted dataclass with the Echo's body, sight and recorded turns.
    Its kind names the class rules it follows, and the fields after it are their memory.
    A faded Echo stays here with a dead body, so that its last arrows still know their owner.
"""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np

from aog.core.types import Point
from aog.ecs.echo_turn import EchoTurn
from aog.ecs.entity import Entity

ECHO_EID = 1_000_000


@dataclass(slots=True)
class EchoState:
    body: Entity
    turns: tuple[EchoTurn, ...]
    visible: np.ndarray
    next_turn: int = 0
    wait: int = 0
    kind: str = ""
    started: bool = False
    left: int = 0
    aim: Point | None = None
    foes: list[int] = field(default_factory=list)
    hitters: list[int] = field(default_factory=list)
    recipe: list[str] = field(default_factory=list)
    brew: str = ""
    spent: bool = False
    over: bool = False
    encore: int = 0
    # Enemies neither see nor hurt such an Echo, and span is its full time in turns.
    untouchable: bool = False
    span: int = 0

    @property
    def active(self) -> bool:
        return self.body.alive

    @property
    def replayed(self) -> bool:
        """Every recorded turn was relived."""
        return self.next_turn >= len(self.turns)

    def sees(self, x: int, y: int) -> bool:
        return bool(self.visible[x, y])
