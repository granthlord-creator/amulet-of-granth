"""
Classes or Structs:
    EnergyComponent: Banked time units a monster spends to act.

Purpose:
    This module stores how much time a monster has saved up.
    Faster monsters bank energy at the same rate but spend less per action, so they act more often.
    It is the heart of the speed system that lets the Deathadder outpace a warrior.

Description:
    EnergyComponent is a mutable slotted dataclass with a single energy integer.
    TimeSystem adds the cost of each player action and lets monsters act while they can afford it.
    Frost hits subtract energy to slow monsters down.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(slots=True)
class EnergyComponent:
    energy: int = 0
