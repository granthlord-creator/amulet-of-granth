"""
Classes or Structs:
    None (constants only).

Purpose:
    This module holds every number of the fight against Queen Ossaria.
    Designers can tune the fight without reading its rules.
    Keeping them here avoids unexplained numbers in the code.

Description:
    MARKS are the shares of her health where the barrier moves, one for each coffin.
    WAVES lists who comes at each mark, and CRAWLERS who slips out in between.
    The turns of a mark include the one it is laid in, so the hero gets one action fewer.
"""

from __future__ import annotations

from aog.core.types import Color

MARKS = (80, 60, 40, 20)
COFFIN_BLOWS = 3
WAVES: tuple[tuple[str, ...], ...] = (
    ("skeleton",) * 4,
    ("skeleton_archer",) * 3 + ("undead_wolf",) * 3,
    ("ghoul",) * 2 + ("bone_knight",) * 2,
    ("crypt_guardian", "bone_knight", "skeleton_archer", "skeleton_archer", "ghoul"),
)
CRAWL_EVERY = 10
CRAWL_LIMIT = 3
CRAWL_REACH = 4
CRAWLERS = ("skeleton",)
LATE_CRAWLERS = ("skeleton_archer", "undead_wolf")
LATE_AFTER = 2

QUEEN_RED: Color = (196, 24, 48)
BARRIER_BLUE: Color = (120, 190, 255)
SWEEP_ZONE, HANDS_ZONE, VEIL_ZONE = "queen_sweep", "queen_hands", "queen_veil"
SWEEP_TURNS, SWEEP_PCT, SWEEP_COOLDOWN = 3, 200, 7
HANDS_TURNS, HANDS_POWER, HANDS_COOLDOWN = 3, 25, 9
HANDS_HOLD = 2
VEIL_TURNS, VEIL_POWER, VEIL_COOLDOWN = 4, 20, 15
VEIL_SLOW = 4
VEIL_AFTER, FLAME_AFTER = 2, 1
ROSE_SPELL, FLAME_SPELL = "queen_rose", "queen_flame"
ROSES_COOLDOWN, FLAME_COOLDOWN = 4, 10
ROSE_FLIGHT, FLAME_FLIGHT = 3, 5
ROSE_SPREAD = 25
FAR_REACH = 8
BARRIER_ACT, UNVEIL_ACT, BURIAL_ACT = "barrier", "unveil", "burial"
CALM_TURNS = 2
CALM_KEY = "cd_queen_calm"
SWEEP_KEY, HANDS_KEY, VEIL_KEY = "cd_sweep", "cd_hands", "cd_veil"
ROSES_KEY, FLAME_KEY = "cd_roses", "cd_flame"
