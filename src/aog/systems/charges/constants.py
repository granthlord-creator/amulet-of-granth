"""
Classes or Structs:
    None (constants of the charges package).

Purpose:
    This module keeps the numbers of a charge in one place.
    The behaviour that announces it and the effect that runs it share them.
    Balancing a charge therefore never needs a change in the rules.

Description:
    CHARGE_REACH is the length of the lane in tiles, and CHARGE_TURNS leaves one step to escape.
    CHARGE_PCT turns the monster's attack into the damage of the hit.
    OFF_BALANCE_TIME is the time a monster loses when its charge finds nobody.
"""

from __future__ import annotations

CHARGE_ZONE = "charge"
CHARGE_COLOR = (235, 70, 50)
CHARGE_REACH = 4
CHARGE_TURNS = 2
CHARGE_PCT = 150
CHARGE_COOLDOWN = 6
CHARGE_KEY = "cd_charge"
OFF_BALANCE_TIME = 100
