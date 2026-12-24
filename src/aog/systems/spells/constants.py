"""
Classes or Structs:
    None

Purpose:
    This module holds the balance numbers and shared keys of the spell system.
    Spell power scaling, the duo unlock threshold and monster cooldown keys are tuned here.
    Spell modules import these names instead of repeating magic numbers.

Description:
    Values are plain module constants in upper snake case.
    Percentages are whole numbers out of one hundred and cooldowns are counted in turns.
    SCHOOL_ELEMENTS maps a school to the element key whose sparks show its hits.
"""

from __future__ import annotations

SCALE_BASE = 100
TIER_INTELLIGENCE: dict[int, int] = {1: 4, 2: 8, 3: 12}
FAIL_PCT_PER_POINT = 8
FAIL_PCT_PER_HEAVY = 6
MAX_FAIL_PCT = 95
FIZZLE = "fizzle"
MONSTER_SCALE_PER_FLOOR = 8
DUO_UNLOCK_KNOWN = 2
MONSTER_COOLDOWN_PREFIX = "cd_"
MISSILE_PAYLOAD = "spell_missile"
ZONE_EFFECT = "spell_zone"
ARROW_STYLE = "arrow"
BOW_WORD = "bow"
CROSSBOW_WORD = "crossbow"
SCHOOL_ELEMENTS: dict[str, str] = {
    "fire": "fire",
    "frost": "frost",
    "poison": "venom",
    "lightning": "storm",
}
SCHOOL_NAMES: dict[str, str] = {
    "blood": "Blood",
    "poison": "Poison",
    "earth": "Earth",
    "fire": "Fire",
    "lightning": "Lightning",
    "frost": "Frost",
    "wind": "Wind",
}
SCHOOL_ORDER: tuple[str, ...] = tuple(SCHOOL_NAMES)
