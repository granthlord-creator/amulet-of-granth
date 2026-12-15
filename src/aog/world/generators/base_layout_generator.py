"""
Classes or Structs:
    BaseLayoutGenerator: Abstract Strategy that carves floor out of solid rock.

Purpose:
    This module defines the common shape of the eight layout builders.
    The level generator can swap one layout for another without knowing how it works.
    New layouts only need a subclass and a registry entry.

Description:
    BaseLayoutGenerator is the Strategy interface with a name and a carve method.
    Carve receives a map that starts as solid wall and a seeded random stream.
    Implementations keep a one-tile wall border around the map edge.
"""

from __future__ import annotations

import random
from abc import ABC, abstractmethod
from typing import ClassVar

from aog.world.game_map import GameMap


class BaseLayoutGenerator(ABC):
    name: ClassVar[str] = ""

    @abstractmethod
    def carve(self, game_map: GameMap, rng: random.Random) -> None:
        """Turn wall into floor to form the layout."""
