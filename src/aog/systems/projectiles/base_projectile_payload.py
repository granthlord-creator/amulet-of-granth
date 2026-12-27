"""
Classes or Structs:
    BaseProjectilePayload: Abstract Strategy for what a projectile does when it hits or lands.

Purpose:
    This module separates how a projectile flies from what it does on arrival.
    Arrows, fire arrows, frost bolts and beams all fly the same way but hit differently.
    Ranged weapons and spells each register their own payloads under unique keys.

Description:
    BaseProjectilePayload is a Strategy with on_hit for creatures and on_end for the final tile.
    ProjectileSystem looks the payload up by the projectile's payload_key at each collision.
    Payloads change the world and append events, exactly like abilities and commands do.
"""

from __future__ import annotations

from abc import ABC, abstractmethod

from aog.core.base_event import BaseEvent
from aog.core.types import Point
from aog.ecs.entity import Entity
from aog.ecs.projectile import Projectile
from aog.ecs.world import World


class BaseProjectilePayload(ABC):
    key: str = ""

    @abstractmethod
    def on_hit(
        self, world: World, projectile: Projectile, target: Entity, events: list[BaseEvent]
    ) -> None:
        """Resolve the projectile striking a creature."""

    def on_end(
        self, world: World, projectile: Projectile, point: Point, events: list[BaseEvent]
    ) -> None:
        """Called once when the projectile stops, at the tile where it stopped."""
