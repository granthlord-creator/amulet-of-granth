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

SUNDERED = "sundered"
SUNDER_DEFENSE_PCT = 50
DISARMED = "disarmed"
DISARM_BOSS_TURNS = 2
DISARM_BLOW_PCT = 50
# What a disarmed enemy can't use, because it needs its weapon for it.
WEAPON_SPELLS = frozenset({"goblin_arrow", "bone_arrow", "orc_chain"})
OPENING = "opening_blow"
FOLLOW_UP_HITS = 2
# Zwerchhau works while Brace has at least this many of its 5 turns left.
COUNTER_LEFT = 2
ZWERCHHAU = "zwerchhau"
THROW_RANGE = 5
THROW_POWER = 1.5
THROW_SCATTER = 6
LUNGE_STEPS = 3
LUNGE_POWER = 1.25
EXECUTE_SHARE = 3
EXECUTE_POWER = 2.5

FURY_CAP = 180
GRUDGE_FURY = 1.5
WOUND_MEMORY = 10
MIST_TURNS = 5
LEAP_RANGE = 4
SPLIT_POWER = 1.75
REND = "rend"
REND_POWER = 0.5
REND_BLEED_PCT = 25
REND_TURNS = 6

PRESSURED = "pressured"
PRESSURE_TURNS = 3
PRESSURE_REACH = 5
PRESSURE_BLOW_PCT = 50
NUMBED = "numbed"
NUMBED_BLOW_PCT = 75
STONE_BREAK_TURNS = 5
STEP_RANGE = 3
PALM_HITS = 4
PALM_POWER = 0.6
ROLL_POWER = 0.5
CRANE = "crane_step"
TIGER_STEP_PCT = 10
TIGER_CAP_PCT = 50
# Tiger Style forgets its target after this many turns without a hit.
TIGER_MEMORY = 2

POISONED_BLADE = "poisoned_blade"
VENOM_JUMP = 3
TOSS_RANGE = 5
SMOKE_TURNS = 4
CALTROPS = "caltrops"
CALTROPS_TURNS = 8
CALTROPS_PCT = 50
CALTROPS_COLOR = (190, 196, 210)
SHADOWSTEP_RANGE = 5
DECOY, DECOYED = "decoy", "decoyed"
DECOY_TURNS = 4
DECOY_BOSS_TURNS = 2
DECOY_COLOR = (222, 184, 96)
# Things that simply lie on the floor: they neither shine nor give off magic.
PLAIN_ZONES = frozenset({CALTROPS, DECOY})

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
HOLY_FOE_MULT = 2
HOLY_RADIUS, WIDE_RADIUS = 1, 2
# The picture of a Holy Ground that covers 5x5 tiles.
WIDE_ART = "wide_blessing"
CRUSADE_BURN_PCT = 50
FAITH = "shield_of_faith"
FAITH_HELD = "faith_held"
CHAINED = "chained"
CHAIN_TURNS, CHAIN_BOSS_TURNS = 3, 1
JUDGEMENT_RANGE = 6
JUDGEMENT_POWER = 0.5
HEAVY_PULL = 2
LAY_ON_HANDS = "lay_on_hands"
HANDS_PCT, HANDS_HOLY_PCT = 20, 40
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
