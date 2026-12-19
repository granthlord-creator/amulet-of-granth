"""
Classes or Structs:
    None

Purpose:
    This package runs the player's mana pool, which most spells spend.
    Maximum mana and regeneration grow with Intelligence and level.
    Blood spells skip it entirely and cost health instead.

Description:
    ManaSystem is the single public class and is created by GameRules.
    Mana is stored in the player's ManaComponent as spent points and regeneration progress.
    It runs on the main thread inside the once-per-turn status tick.
"""

from __future__ import annotations

from aog.systems.mana.mana_system import ManaSystem

__all__ = ["ManaSystem"]
