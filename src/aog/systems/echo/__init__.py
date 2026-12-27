"""
Classes or Structs:
    None

Purpose:
    This package holds the rules of the Echo, the ghost left behind by a rewind.
    The Echo repeats the turns the player erased, with half of the player's power.
    Keeping it in its own package keeps the combat and turn systems small.

Description:
    EchoRules weakens numbers and EchoSystem runs the Echo's life.
    EchoPerformer replays single turns and FoePicker chooses whom a monster goes for.
    Import the modules directly, because low-level systems use EchoRules and would form a cycle.
"""

from __future__ import annotations
