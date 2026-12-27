"""
Classes or Structs:
    EchoState: The player's Echo on the current floor and the turns it still has to replay.

Purpose:
    This module holds the ghost that repeats the turns the player rewound.
    It lives in the world but outside the entity list, so it never blocks a tile.
    Being part of the world means that rewind, peek and replay all handle it for free.

Description:
    EchoState is a mutable slotted dataclass with the Echo's body, sight and recorded turns.
    The wait field counts the time units left until the next recorded turn starts.
    A faded Echo stays here with a dead body, so that its last arrows still know their owner.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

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

    @property
    def active(self) -> bool:
        return self.body.alive

    @property
    def finished(self) -> bool:
        """Every recorded turn was replayed and its time has passed."""
        return self.wait <= 0 and self.next_turn >= len(self.turns)

    def sees(self, x: int, y: int) -> bool:
        return bool(self.visible[x, y])
