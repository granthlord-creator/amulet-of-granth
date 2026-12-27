"""
Classes or Structs:
    None (constants of the charges package).

Purpose:
    This module keeps the numbers of a charge in one place.
    Every monster that charges shares them, so the player learns one rule.
    Balancing a charge therefore never needs a change in the rules.

Description:
    CHARGE_REACH is how many tiles away the victim may stand, and CHARGE_PCT its damage.
    CHARGE_KEY names the recharge among the monster's buffs, counted in turns.
    CHARGE is the key of the floating text that tells the player what happened.
"""

from __future__ import annotations

CHARGE = "charge"
CHARGE_REACH = 3
CHARGE_PCT = 125
CHARGE_COOLDOWN = 6
CHARGE_KEY = "cd_charge"
