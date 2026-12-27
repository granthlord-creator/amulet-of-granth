"""
Classes or Structs:
    RegionBox: Frozen rectangle of map tiles given to one region.
    BaseRegion: Abstract Strategy that fills one box of a floor with its own kind of terrain.

Purpose:
    This module defines the small building blocks that mixed floors are made of.
    One floor can hold a cave, a maze and a pillared hall side by side.
    New kinds of terrain only need one more subclass and a line in the registry.

Description:
    BaseRegion is the Strategy interface with a name, a weight and a carve method.
    A region changes tiles inside its box only and must leave some floor there.
    Joining the pieces is the RegionConnector's job, so regions may stay closed.
"""

from __future__ import annotations

import random
from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import ClassVar

from aog.world.game_map import GameMap


@dataclass(frozen=True, slots=True)
class RegionBox:
    x: int
    y: int
    w: int
    h: int


class BaseRegion(ABC):
    name: ClassVar[str] = ""
    weight: ClassVar[int] = 10

    @abstractmethod
    def carve(self, game_map: GameMap, rng: random.Random, box: RegionBox) -> None:
        """Shape the terrain inside the box."""
