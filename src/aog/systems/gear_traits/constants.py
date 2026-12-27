"""
Classes or Structs:
    None (constants).

Purpose:
    This module names the buffs and marks behind the traits of weapons and armour.
    Buffs wait on the hero until their moment comes.
    One place for them keeps rules, texts and tests in step.

Description:
    The buff names match the entries of the shared BUFFS table.
    CRUSHED marks a monster that a crit has stunned already.
    LOW_PART is the share of health, one third, below which a creature is badly hurt.
"""

from __future__ import annotations

SPRINGING = "springing"
STEADY_AIM = "steady_aim"
CRUSHED = "crushed"
IMPATIENT = "impatient"
NERVOUS = "nervous"
TIPSY = "tipsy"
SHOWY_LOSS_PCT = 20
BOAST_SHARE = 4
LOW_PART = 3
