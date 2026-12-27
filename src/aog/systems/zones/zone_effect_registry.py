"""
Classes or Structs:
    ZoneEffectRegistry: Lookup from zone effect key to its Strategy.

Purpose:
    This module lets spells and items teach the zone engine new ground effects.
    The zone engine itself never imports the spells that create zones.
    Adding a new lingering effect is therefore a single registration.

Description:
    ZoneEffectRegistry is a plain Registry wrapped around a dictionary.
    Registering a key twice raises, which catches copy-paste mistakes early.
    It is filled while GameRules is built and is read-only afterwards.
"""

from __future__ import annotations

from aog.systems.zones.base_zone_effect import BaseZoneEffect


class ZoneEffectRegistry:
    def __init__(self) -> None:
        self._by_key: dict[str, BaseZoneEffect] = {}

    def register(self, effect: BaseZoneEffect) -> None:
        if effect.key in self._by_key:
            raise ValueError(f"zone effect {effect.key!r} registered twice")
        self._by_key[effect.key] = effect

    def get(self, key: str) -> BaseZoneEffect | None:
        return self._by_key.get(key)

    @property
    def keys(self) -> tuple[str, ...]:
        return tuple(self._by_key)
