"""
Classes or Structs:
    DebugFlags: Cheat switches that exist only in a debug arena world.

Purpose:
    This module holds the switches the debug arena uses to bend the rules.
    God mode keeps the player alive and frozen AI makes monsters stand still.
    Normal runs never create it, so the switches cannot leak into real play.

Description:
    DebugFlags is a mutable slotted dataclass stored on World.debug, which is None in normal runs.
    Because it lives in the World it is copied into every rewind snapshot and future peek.
    Only the debug commands change it, so turning a switch is recorded like any other action.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(slots=True)
class DebugFlags:
    god_mode: bool = False
    frozen_ai: bool = False
