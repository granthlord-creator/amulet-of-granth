"""
Classes or Structs:
    None

Purpose:
    This package gives arrows, bolts and spells real travel time across the map.
    Projectiles are part of the world, so they are rewound, saved and peeked like everything else.
    Other systems plug in what a projectile does on impact through payload Strategies.

Description:
    ProjectileSystem moves projectiles and resolves collisions with the help of PayloadRegistry.
    BaseProjectilePayload is the Strategy interface that ranged weapons and spells implement.
    Everything here runs on the main thread inside a command's time advance.
"""

from __future__ import annotations

from aog.systems.projectiles.base_projectile_payload import BaseProjectilePayload
from aog.systems.projectiles.payload_registry import PayloadRegistry
from aog.systems.projectiles.projectile_system import ProjectileSystem

__all__ = ["BaseProjectilePayload", "PayloadRegistry", "ProjectileSystem"]
