"""
Classes or Structs:
    None (constants).

Purpose:
    This module names the buffs, memories and numbers of the weapon habits.
    Buffs wait on the hero until their moment comes, and stamps remember turns and counts.
    One place for them keeps rules, texts and tests in step.

Description:
    The buff names match the entries of the shared BUFFS and MONSTER_BUFFS tables.
    Stamps are keys of the stamps table in the StatusComponent.
    Turns are counted in ticks of the world.
"""

from __future__ import annotations

RIPOSTE = "riposte"
QUICK_FEET = "quick_feet"
FIST_STEP = "fist_step"
VAULTING = "vaulting"
RINGING = "ringing"
KINDLED = "kindled"
BATTERED = "battered"

RIPOSTE_STAMP = "riposte_turn"
WARD_STAMP, WARD_LEFT = "ward_turn", "ward_left"
BROKEN_STAMP = "broken_pct"
FIST_FOE, FIST_HITS = "fist_foe", "fist_hits"
FLEET_STAMP = "fleet_turn"
BOLTS_USED, SHOT_END = "bolts_used", "shot_end"

BATTER_MEMORY = 2
TWIST_BLEED, TWIST_TURNS = 2, 4
HEAVY_SLOW_TURNS = 2
FIST_ROW = 2
FLEET_REST = 3
RELOAD_AFTER = 2
SPEAR_REACH = 2
FIST_WEIGHT_TIME = 110
