"""
Classes or Structs:
    FloorState: Terrain, monsters and items of one floor, kept while the player is away.

Purpose:
    This module makes floors persist between visits.
    Walking back up the stairs returns you to the same floor with the same wounded monsters.
    Each biome's floors are generated once and then stored here.

Description:
    FloorState is a mutable slotted dataclass holding a GameMap, monsters, items and a name.
    FloorSystem moves the live entities and items into it when the player leaves the floor.
    The map is shared between snapshots, while monsters and items are copied.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from aog.core.types import Point
from aog.ecs.entity import Entity
from aog.ecs.shop import Shop
from aog.world.game_map import GameMap


@dataclass(slots=True)
class FloorState:
    game_map: GameMap
    name: str
    monsters: list[Entity] = field(default_factory=list)
    items: dict[Point, str] = field(default_factory=dict)
    coffins: dict[Point, str] = field(default_factory=dict)
    altars: dict[Point, str] = field(default_factory=dict)
    shops: dict[Point, Shop] = field(default_factory=dict)
    gold: dict[Point, int] = field(default_factory=dict)
    portals: dict[Point, int] = field(default_factory=dict)
