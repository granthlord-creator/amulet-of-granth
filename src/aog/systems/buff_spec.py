"""
Classes or Structs:
    BuffSpec: Frozen display name and duration of one timed buff.

Purpose:
    This module describes the timed effects that potions grant.
    Haste, Sloth, Might and Stoneskin each need a label and a length.
    The HUD and the status system both read the same record.

Description:
    BuffSpec is a frozen slotted dataclass with a display name and a number of turns.
    The BUFFS table in systems constants maps buff keys to these records.
    StatusSystem counts the turns down and removes the buff when they run out.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class BuffSpec:
    display_name: str
    turns: int
