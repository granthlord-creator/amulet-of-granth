"""
Classes or Structs:
    None

Purpose:
    This module holds the balance numbers of Champion powers.
    They sit together so that tuning one never means searching through the rules.
    Strength bonuses and spawn chances live in the champions data file instead.

Description:
    Values are plain module constants in upper snake case.
    Percentages are whole numbers out of one hundred and durations are counted in turns.
    Zone lengths include the turn in which the zone appears.
"""

from __future__ import annotations

SWIFT_PCT = 20
WATCHFUL_PCT = 150
WARDED_PCT = 30
FRENZY_PCT = 15
FRENZY_MAX = 5
VAMPIRIC_PCT = 30
AURA_RANGE = 3
AURA_PCT = 50
BOND_RANGE = 6
STOLEN_SAND_MAX = 5
REWIND_TURNS = 3
REWIND_HEALTH_PCT = 50
BURST_RADIUS = 1
BURST_TURNS = 3
ECHO_TURNS = 2
BURST_ZONE = "champion_burst"
ECHO_ZONE = "champion_echo"
BURST_COLOR = (190, 120, 235)
ECHO_COLOR = (90, 170, 255)

SUITING_PCT = 75
PARTNER_PCT = 50
SPOILS_TRIES = 60
PARTNER_TRIES = 12
