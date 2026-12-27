"""
Classes or Structs:
    None (constants).

Purpose:
    This module names the buffs and numbers behind the traits of small gear.
    The buffs wait on the hero until their moment comes.
    One place for them keeps rules, texts and tests in step.

Description:
    The names match the entries of the shared BUFFS table.
    FORTIFY_TURNS is how long the shield of a potion lasts.
    A hit is heavy when it takes more than one part in HEAVY_PART of the hero's health.
"""

from __future__ import annotations

VENGEFUL = "vengeful"
SLIPPERY = "slippery"
DUG_IN = "dug_in"
FORTIFY_TURNS = 10
HEAVY_PART = 3
