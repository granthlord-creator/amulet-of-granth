"""
Classes or Structs:
    None (constants of the crafts package).

Purpose:
    This module keeps the numbers of the class abilities in one place.
    The abilities, their lasting rules and the texts of the interface share them.
    Balancing a class therefore never needs a change in the rules.

Description:
    Percentages are whole numbers out of one hundred, and durations are counted in turns.
    The keys name damage over time and ground zones in the copied game state.
    BREWS lists the potions an Alchemist can pour into bombs, with a short description.
"""

from __future__ import annotations

BLADE_POISON = "blade_poison"
BLADE_POISON_TURNS = 12
BLADE_POISON_SHARE = 4

KUNAI_PAYLOAD = "kunai"
KUNAI_RANGE = 5
KUNAI_SHARE = 2
KUNAI_EVERY = 6
KUNAI_SPEED = 12
KUNAI_COLOR = (190, 200, 215)

BLOOD_CURSE = "blood_curse"
CURSE_RANGE = 7
CURSE_TURNS = 8
CURSE_LIMIT = 3
CURSE_BLEED = 1
CURSE_SHARE_PCT = 50
REFUND_PCT = 10
DEBT_TURNS = 10
HARVEST_POWERS = (5, 7, 9)

HOLY_ZONE = "holy_ground"
HOLY_COLOR = (255, 226, 130)
HOLY_TURNS = 8
HOLY_BURN_PCT = 7
HOLY_FOE_MULT = 3
RETRIBUTION = "retribution"
FADED_REACH = 1
BROKEN_REACH = 2

BOMB_RANGE = 7
BOMB_POWER = 8
BREW_BOMBS = 3
BREW_POISON = 3
BREW_POISON_TURNS = 5
BREW_TURNS = 5
BREW_MIGHT_PCT = 150
BREWS: dict[str, str] = {
    "potion_poison": f"poisons the group for {BREW_POISON_TURNS} turns",
    "potion_sloth": f"slows the group for {BREW_TURNS} turns",
    "potion_might": "50% more damage",
    "potion_stoneskin": "turns the group to stone for 1 turn",
    "potion_haste": "throwing takes no time",
    "potion_purity": f"melts armour for {BREW_TURNS} turns",
}
