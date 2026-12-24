"""
Classes or Structs:
    None (package marker for straight-line charges).

Purpose:
    This package holds the rules of a monster that runs at its prey.
    A charge is announced a turn ahead, so stepping aside always beats it.
    Keeping it apart lets later monsters charge as well.

Description:
    The constants module holds the zone key, reach, delay and strength.
    ChargeZoneEffect runs the charge when its marked lane runs out.
    GameRules registers the effect with the ZoneEffectRegistry.
"""

from __future__ import annotations
