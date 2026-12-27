"""
Classes or Structs:
    FixtureKind: Enum of the fixed things on a floor that give off light.
    LightFixture: Frozen place of one fixed light.

Purpose:
    This module names the lights that belong to the building itself.
    Torches, glowing scorch marks, stairs and crystals never move during a run.
    Because they are fixed, their shadows only have to be computed once.

Description:
    LightFixture is a frozen slotted dataclass that stores the tile the fixture stands on.
    A torch hangs on a wall tile, so its light starts from the floor tile below it.
    The phase property gives every fixture its own flicker rhythm.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum

from aog.core.types import Point


class FixtureKind(Enum):
    TORCH = "torch"
    EMBERS = "embers"
    STAIRS_DOWN = "stairs_down"
    STAIRS_UP = "stairs_up"
    CRYSTAL = "crystal"
    WINDOW = "window"
    CANDLES = "candles"
    CAMPFIRE = "campfire"


ON_WALLS = frozenset({FixtureKind.TORCH, FixtureKind.WINDOW})


@dataclass(frozen=True, slots=True)
class LightFixture:
    kind: FixtureKind
    x: int
    y: int

    @property
    def lit_from(self) -> Point:
        """The tile whose surroundings the light can reach."""
        return (self.x, self.y + 1) if self.kind in ON_WALLS else (self.x, self.y)

    @property
    def phase(self) -> float:
        return (self.x * 12.9898 + self.y * 78.233) % 6.283
