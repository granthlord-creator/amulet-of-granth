"""
Classes or Structs:
    Projectile: An arrow, bolt or spell that is still flying across the map.

Purpose:
    This module stores everything about a missile that takes more than one turn to arrive.
    Because projectiles live in the world, they are saved, rewound and peeked like monsters.
    Seeing a slow fireball mid-flight is what lets a careful player step out of its way.

Description:
    Projectile is a mutable slotted dataclass in the Entity-Component-System data style.
    The path is traced once at launch, and index points at the tile the projectile occupies.
    ProjectileSystem moves it, and a payload Strategy chosen by payload_key resolves each hit.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from aog.core.types import Color, Point


# The entry in the data of a homing shot that names the only one it can hit.
SEEKS = "seeks"


@dataclass(slots=True)
class Projectile:
    pid: int
    owner_eid: int
    payload_key: str
    origin: Point
    path: tuple[Point, ...]
    speed: int
    power: int = 0
    pierce: bool = False
    max_hits: int = 0
    color: Color = (255, 255, 255)
    style: str = "bolt"
    index: int = -1
    budget: int = 0
    held: bool = False
    hit_eids: list[int] = field(default_factory=list)
    data: dict[str, int | str] = field(default_factory=dict)

    @property
    def stopped(self) -> bool:
        """Whether the last hit ended the flight; piercing shots may have a limit."""
        return not self.pierce or 0 < self.max_hits <= len(self.hit_eids)

    @property
    def point(self) -> Point:
        return self.path[self.index] if 0 <= self.index < len(self.path) else self.origin

    @property
    def previous(self) -> Point:
        return self.path[self.index - 1] if self.index >= 1 else self.origin

    @property
    def finished(self) -> bool:
        return self.index >= len(self.path) - 1
