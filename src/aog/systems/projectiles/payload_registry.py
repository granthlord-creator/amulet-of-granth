"""
Classes or Structs:
    PayloadRegistry: Lookup from payload key to the Strategy that resolves a projectile hit.

Purpose:
    This module lets independent systems teach the projectile engine new kinds of missile.
    The ranged weapon system registers arrows and bolts, and the spell system registers spells.
    The projectile engine never needs to import either of them.

Description:
    PayloadRegistry is a plain Registry wrapped around a dictionary.
    Registering a key twice is an error, which catches copy-paste mistakes early.
    It is filled once while GameRules is built and is read-only afterwards.
"""

from __future__ import annotations

from aog.systems.projectiles.base_projectile_payload import BaseProjectilePayload


class PayloadRegistry:
    def __init__(self) -> None:
        self._by_key: dict[str, BaseProjectilePayload] = {}

    def register(self, payload: BaseProjectilePayload) -> None:
        if payload.key in self._by_key:
            raise ValueError(f"payload {payload.key!r} registered twice")
        self._by_key[payload.key] = payload

    def get(self, key: str) -> BaseProjectilePayload | None:
        return self._by_key.get(key)

    @property
    def keys(self) -> tuple[str, ...]:
        return tuple(self._by_key)
