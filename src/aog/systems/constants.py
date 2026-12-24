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
    BUFFS and MONSTER_BUFFS give labels and durations, and BUFF_BONUSES the stats spell buffs grant.
"""

from __future__ import annotations

from aog.systems.buff_bonus import BuffBonus
from aog.systems.buff_spec import BuffSpec

BASE_HP = 10
HP_PER_VIT = 2
BASE_CRIT = 5
MAX_CRIT = 50
MAX_DODGE = 40
MONSTER_CRIT = 5
BASE_SAND = 3
MIN_SPEED = 3
SIGHT_RADIUS = 9
DISTRACTED_PCT = 50
FIGHT_NOISE_RANGE = 5
PATROL_PACE = 2
PATROL_REST = 2
PATROL_PATIENCE = 3
TURNS_PER_LINE = 3
REGEN_EVERY = 20
REGEN_LIMIT_PCT = 50
REST_SAND = 1
MIN_REGEN_EVERY = 4
MONSTER_DROP_CHANCE = 0.065
BASE_MANA = 6
MANA_PER_INT = 3
MANA_PER_LEVEL = 2
MANA_REGEN_BASE = 25
MANA_REGEN_PER_INT = 5
MANA_REGEN_PER_LEVEL = 2
MONSTER_CONSUMABLE_CHANCE = 0.105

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
STONESKIN_DEFENSE = 12
DEFENSE_HALF = 50
MAX_MITIGATION = 75
IMMUNE = 100
ENCHANT_DEFENSE = 3
POISON_POTION_DAMAGE = 4
POISON_POTION_KEY = "potion_poison"

BUFFS: dict[str, BuffSpec] = {
    "haste": BuffSpec("Hasted", 15),
    "sloth": BuffSpec("Slowed", 10),
    "might": BuffSpec("Mighty", 20),
    "stoneskin": BuffSpec("Stoneskin", 20),
    "rage": BuffSpec("Raging", 10),
    "elven_grace": BuffSpec("Graceful", 8),
    "iron_will": BuffSpec("Iron-willed", 10),
    "bloodlust": BuffSpec("Bloodthirsty", 12),
    "hidden": BuffSpec("Hidden", 6),
    "mist": BuffSpec("Mist", 3),
    "statue": BuffSpec("Stone", 5),
    "brace": BuffSpec("Braced", 5),
    "holy_guard": BuffSpec("Guarded by light", 3),
    "ambush": BuffSpec("Ready to ambush", 3),
    "poisoned_blade": BuffSpec("Poison-bladed", 12),
    "stone_ward": BuffSpec("Stone-warded", 15),
    "earthen_might": BuffSpec("Earth-strong", 15),
    "mountain_heart": BuffSpec("Mountain-hearted", 20),
    "granite_form": BuffSpec("Granite", 10),
    "blood_pact": BuffSpec("Blood-pacted", 10),
    "bloodstone": BuffSpec("Bloodstone-skinned", 12),
    "thornrot": BuffSpec("Thornrot-hided", 12),
    "magma_shell": BuffSpec("Magma-shelled", 12),
    "thunder_ward": BuffSpec("Thunder-warded", 12),
    "weakened": BuffSpec("Weakened", 6),
    "glacier_shell": BuffSpec("Glacier-shelled", 14),
}
BUFF_BONUSES: dict[str, BuffBonus] = {
    "stone_ward": BuffBonus(defense=15),
    "earthen_might": BuffBonus(stats={"str": 4}),
    "mountain_heart": BuffBonus(defense=9),
    "bloodlust": BuffBonus(damage_pct=25),
    "granite_form": BuffBonus(stats={"spd": -3}, defense=30, thorns=4),
    "blood_pact": BuffBonus(damage_pct=40),
    "bloodstone": BuffBonus(defense=24, thorns=4, lifesteal=4),
    "thornrot": BuffBonus(defense=9, thorns=6),
    "magma_shell": BuffBonus(defense=18, thorns=5),
    "thunder_ward": BuffBonus(defense=15, thorns=6),
    "weakened": BuffBonus(damage_pct=-25),
    "glacier_shell": BuffBonus(defense=24),
}
MONSTER_BUFFS: dict[str, BuffSpec] = {
    "fear": BuffSpec("Afraid", 5),
    "hex": BuffSpec("Hexed", 8),
    "slowed": BuffSpec("Slowed", 4),
    "frozen": BuffSpec("Frozen", 2),
    "hasted": BuffSpec("Hasted", 6),
    "rooted": BuffSpec("Rooted", 3),
    "drummed": BuffSpec("Driven by drums", 2),
    "scorched": BuffSpec("Scorched", 3),
    "spirit_ward": BuffSpec("Spirit-shielded", 4),
}
MONSTER_SLOW_PCT = 40
MONSTER_HASTE_PCT = 50
DRUM_HASTE_PCT = 30
SHIELD_BLOCK_PCT = 50
SPIRIT_WARD = "spirit_ward"
SPIRIT_WARD_PCT = 40

RAGE_DAMAGE_PCT = 50
RAGE_DEFENSE = 9
IRON_WILL_DEFENSE = 12
ELVEN_GRACE_DODGE = 20
STONE_SKIN_BASE = 5
MARTIAL_BASE = 3
MARTIAL_SPEED = 2
MARTIAL_DODGE = 10
MARTIAL_ATTACK_TIME = 80
BASE_CRIT_MULT = 200
BACKSTAB_CRIT_MULT = 125
HEX_DAMAGE_PCT = 30
HEX_BLEED = 2
MONSTER_BLEED_DAMAGE = 2
BLOODLUST_KILL_TURNS = 3
HEADBUTT_BASE = 4

STR_DAMAGE_PCT = 3
STR_FLAT_DIVISOR = 8
DEX_SHOT_PCT: dict[str, int] = {"bow": 3, "crossbow": 2}
ABILITY_PCT_PER_INT = 5
ABILITY_PCT_PER_LEVEL = 3

MIN_STEALTH = -50
MAX_STEALTH = 90
HEAVY_STEALTH_PENALTY = 8
NOTICE_FAR_PCT = 30
STEALTH_EFFECT_PCT = 60
SUSPICION_GAIN_PCT = 50
SUSPICION_LOSS = 15

GUARD_BUFFS: dict[str, int] = {"brace": 40, "holy_guard": 25}
UNTOUCHABLE_BUFFS: tuple[str, ...] = ("statue", "mist")

LEVEL_UP_PERKS = False
PERK_EVERY_LEVELS = 3
MUTATION_EVERY_LEVELS = 5
BASE_PERK_CHOICES = 3
