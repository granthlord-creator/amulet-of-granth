"""
Classes or Structs:
    None

Purpose:
    This package runs lingering area effects that stay on the ground for several turns.
    Spells such as Fetid Hands create zones that keep hurting whoever stands inside.
    Zones live in the world, so they are rewound, saved and peeked like everything else.

Description:
    ZoneSystem creates and ticks GroundZone data, and ZoneEffectRegistry maps keys to effects.
    BaseZoneEffect is the Strategy interface every zone effect implements.
    Everything here runs on the main thread inside a command's time advance.
"""

from __future__ import annotations

from aog.systems.zones.base_zone_effect import BaseZoneEffect
from aog.systems.zones.zone_effect_registry import ZoneEffectRegistry
from aog.systems.zones.zone_system import ZoneSystem

__all__ = ["BaseZoneEffect", "ZoneEffectRegistry", "ZoneSystem"]
