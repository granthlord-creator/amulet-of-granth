"""
Classes or Structs:
    None

Purpose:
    This package holds bows, crossbows and their ammunition rules.
    Equipping a launcher and ammo turns the default attack into an aimed shot.
    Shots fly as projectiles through the shared projectile engine.

Description:
    RangedSystem is the public entry point created by GameRules.
    It satisfies TargetingProviderProtocol for the targeting overlay, and AmmoStacks counts ammo.
    Everything here runs on the main thread inside a command.
"""

from __future__ import annotations

from aog.systems.ranged.ammo_stacks import MAX_STACK, AmmoStacks
from aog.systems.ranged.ranged_loadout import AMMO_SLOT, RangedLoadout
from aog.systems.ranged.ranged_system import FIRE_SLOT, RangedSystem

__all__ = ["AMMO_SLOT", "FIRE_SLOT", "MAX_STACK", "AmmoStacks", "RangedLoadout", "RangedSystem"]
