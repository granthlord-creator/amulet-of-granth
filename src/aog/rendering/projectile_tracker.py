"""
Classes or Structs:
    ProjectileTracker: Keeps a gliding pixel position for every projectile in flight.

Purpose:
    This module makes missiles glide between tiles instead of jumping.
    The picture, the light and the trail of a fireball must all agree on where it is.
    One shared tracker gives them the same answer.

Description:
    ProjectileTracker eases a position per projectile id towards its tile once per frame.
    Projectiles that are gone from the world are forgotten.
    It only holds cosmetic state and never changes the world.
"""

from __future__ import annotations

from aog.ecs.projectile import Projectile
from aog.ecs.world import World
from aog.rendering.camera import Camera

GLIDE_RATE = 18.0


class ProjectileTracker:
    def __init__(self) -> None:
        self._drawn: dict[int, tuple[float, float]] = {}
        self._waits: dict[int, float] = {}

    def hold(self, pid: int, seconds: float) -> None:
        """Keep a missile out of sight until the bow that shoots it has been drawn."""
        self._waits[pid] = seconds

    def waiting(self, pid: int) -> bool:
        return pid in self._waits

    def position(self, projectile: Projectile) -> tuple[float, float]:
        return self._drawn.get(projectile.pid, Camera.tile_center(*projectile.origin))

    def last(self, pid: int) -> tuple[float, float] | None:
        """Where a missile was drawn last, or None when the screen never showed it."""
        return self._drawn.get(pid)

    def update(self, world: World, dt: float) -> None:
        blend = min(1.0, dt * GLIDE_RATE)
        drawn: dict[int, tuple[float, float]] = {}
        self._waits = {pid: left - dt for pid, left in self._waits.items() if left > dt}
        for projectile in world.projectiles:
            if projectile.pid in self._waits:
                continue
            tx, ty = Camera.tile_center(*projectile.point)
            px, py = self.position(projectile)
            drawn[projectile.pid] = (px + (tx - px) * blend, py + (ty - py) * blend)
        self._drawn = drawn
