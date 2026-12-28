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
WEAPON_SPELLS = frozenset({"goblin_arrow", "bone_arrow", "orc_chain", "orc_net"})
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

FURY_CAP = 90
GRUDGE_FURY = 1.5
WOUND_MEMORY = 10
MIST_TURNS = 5
LEAP_RANGE = 4
LEAP_POWER = 0.6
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
TAR = "tar_flask"
WEB = "web"
PLAIN_ZONES = frozenset({CALTROPS, DECOY, TAR, WEB})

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
HEAVY_CURSE_MULT = 3
INHERIT_REACH = 5
HARVEST_DEBT_CAP_PCT = 50
VEIL_WARD_PCT, VEIL_TURNS = 25, 8
VEIN_POWER = 12
VEIN_REFUND_PCT = 5
TERRIFIED = "terrified"
TERROR_TURNS, TERROR_CHAMPION_TURNS = 3, 1
SHARE_WOUNDS = "share_wounds"
SHARE_WOUNDS_TURNS = 4
WOUND_SHARE_PCT, WOUND_SHARE_BOSS_PCT = 50, 25
BLOOD_PRICE_PER_PCT = 2
BLOOD_PRICE_CAP_PCT = 50
HARVEST_POWERS = (5, 7, 9)

HOLY_ZONE = "holy_ground"
HOLY_GROUNDS = frozenset({HOLY_ZONE, "light_bridge"})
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
STRONG_BREW_BOMBS = 5
STONE_PROOF = "stone_proof"
STONE_PROOF_TURNS = 5
STONE_BOSS_TURNS = 2
CLOUD = "toxic_cloud"
CLOUD_TURNS = 3
# Might and Haste change the bomb itself, so they leave no cloud.
CLOUDS = {
    "potion_poison": ("cloud_poison", (120, 200, 80)),
    "potion_sloth": ("cloud_sloth", (150, 130, 190)),
    "potion_stoneskin": ("cloud_stone", (190, 190, 200)),
    "potion_purity": ("cloud_purity", (150, 225, 235)),
}
FLASK_RANGE = 7
TAR_TURNS = 5
TAR_COLOR = (78, 66, 84)
BURNING_TAR = "burning_tar"
TAR_FIRE_POWER = 3
TAR_FIRE_TURNS = 3
TAR_FIRE_COLOR = (255, 150, 60)
ACID = "acid_flask"
ACID_POWER = 3
ACID_TURNS = 4
ACID_COLOR = (170, 230, 60)
MUTAGEN = "mutagen"
MUTAGEN_TURNS = 8
MUTAGEN_PCT_PER_INT = 5
MUTAGEN_WARD_PCT = 20
FIELD_BREW = "field_brew"
FIELD_BREW_CHOICES = 3
HEALING = "potion_healing"
# Its bonus never ends, so nobody may brew it.
NEVER_BREWED = frozenset({"potion_fortitude"})
LONG_BREW_FACTOR, LONG_HASTE_FACTOR = 3, 2
BREWS: dict[str, str] = {
    "potion_poison": f"poisons the group for {BREW_POISON_TURNS} turns",
    "potion_sloth": f"slows the group for {BREW_TURNS} turns",
    "potion_might": "50% more damage",
    "potion_stoneskin": "turns the group to stone for 1 turn",
    "potion_haste": "throwing takes no time",
    "potion_purity": f"melts armour for {BREW_TURNS} turns",
}
