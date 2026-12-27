"""
Classes or Structs:
    None (package marker for goblin bombs).

Purpose:
    This package holds the rules of thrown bombs.
    Bombs hurt everyone near them, whoever threw them.
    Keeping them apart lets later enemies or items reuse them.

Description:
    The constants module holds the zone key, size, delay and strength.
    BombZoneEffect resolves the explosion when the zone runs out.
    GameRules registers the effect with the ZoneEffectRegistry.
"""
from __future__ import annotations


