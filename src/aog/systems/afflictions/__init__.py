"""
Classes or Structs:
    None

Purpose:
    This package applies lingering harm and conditions such as burning, slows and freezes.
    Spells, ammunition and monster casters all use it so the rules stay consistent.
    The status tick drives it once per turn.

Description:
    AfflictionSystem is the single public class and is created by GameRules.
    Damage over time lives in StatusComponent.dots and conditions in StatusComponent.buffs.
    It runs on the main thread inside a command's time advance.
"""

from __future__ import annotations

from aog.systems.afflictions.affliction_system import AfflictionSystem

__all__ = ["AfflictionSystem"]
