"""
Classes or Structs:
    None

Purpose:
    This package holds the game rules as systems that act on the world's components.
    Stats, combat, status effects, time, floors, items and abilities each have their own system.
    Commands call these systems, so the rules never depend on input or rendering.

Description:
    Every system receives its collaborators through its constructor.
    GameRules wires them together once and is shared by the live world and simulations.
    The module re-exports GameRules and DerivedStats for callers.
"""

from __future__ import annotations

from aog.systems.derived_stats import DerivedStats
from aog.systems.game_rules import GameRules

__all__ = ["DerivedStats", "GameRules"]
