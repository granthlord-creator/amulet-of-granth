"""
Classes or Structs:
    None

Purpose:
    This module holds the balance numbers used by the game rules.
    Health, crit, dodge, status effects, regeneration and drop chances are all tuned here.
    Systems import these names instead of repeating magic numbers.

Description:
    Values are plain module constants in upper snake case.
    Percentages are whole numbers out of one hundred and durations are counted in turns.
    The BUFFS table maps each potion buff to its display name and duration.
"""

from __future__ import annotations

from aog.systems.buff_spec import BuffSpec

BASE_HP = 10
HP_PER_VIT = 2
BASE_CRIT = 5
MAX_CRIT = 50
MAX_DODGE = 40
MONSTER_CRIT = 5
BASE_SAND = 3
MIN_SPEED = 3
AWARE_RANGE = 7
REGEN_EVERY = 20
MIN_REGEN_EVERY = 4
MONSTER_DROP_CHANCE = 0.05
MONSTER_CONSUMABLE_CHANCE = 0.08

FIRE_ELEMENTAL_BONUS = 3
OTHER_ELEMENTAL_BONUS = 1
VENOM_POISON = 2
VENOM_TURNS = 4
STORM_CHANCE = 25
STORM_DAMAGE = 6

POISON_TURNS = 5
BLEED_TURNS = 6
BLEED_PCT = 4
BLEED_MAX_STACKS = 4

FOG_TURNS = 12
HASTE_SPEED = 5
SLOTH_SPEED = 4
MIGHT_DAMAGE = 3
STONESKIN_DEFENSE = 4
POISON_POTION_DAMAGE = 4

BUFFS: dict[str, BuffSpec] = {
    "haste": BuffSpec("Hasted", 15),
    "sloth": BuffSpec("Slowed", 10),
    "might": BuffSpec("Mighty", 20),
    "stoneskin": BuffSpec("Stoneskin", 20),
}
