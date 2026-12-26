"""
Classes or Structs:
    None

Purpose:
    This module names every numeric modifier a race, class, perk or mutation can carry.
    Keeping the names in one place stops a typo in the JSON from silently doing nothing.
    The content loader rejects any modifier that is not listed here.

Description:
    Each constant is the string key used in the "mods" objects of the JSON files.
    MOD_KEYS collects them all so loaders and tests can validate data against it.
    Values are always integers that add up across sources, so combinations stack naturally.
"""

from __future__ import annotations

MAX_HP_PCT = "max_hp_pct"
DEFENSE = "defense"
CRIT = "crit"
DODGE = "dodge"
SAND = "sand"
LIFESTEAL = "lifesteal"
THORNS = "thorns"
REGEN = "regen"
ELEMENTAL_PCT = "elemental_pct"
DAMAGE_PCT = "damage_pct"
CRIT_DAMAGE_PCT = "crit_damage_pct"
BLOCK = "block"
LUCK = "luck"
HEADBUTT = "headbutt"
BLEED_RESIST = "bleed_resist"
RESIST_FIRE = "resist_fire"
RESIST_FROST = "resist_frost"
RESIST_STORM = "resist_storm"
RESIST_VENOM = "resist_venom"
XP_PCT = "xp_pct"
PERK_CHOICES = "perk_choices"
ID_ON_PICKUP = "id_on_pickup"
SCROLL_MISREAD = "scroll_misread"
TELEPORT_FAIL = "teleport_fail"
STEALTH = "stealth"
TWO_HAND_PENALTY = "two_hand_penalty"
HEAVY_DODGE_PENALTY = "heavy_dodge_penalty"
HEAVY_NO_SLOW = "heavy_no_slow"
NO_HELMET = "no_helmet"
NO_SHIELD = "no_shield"
HEALING_PCT = "healing_pct"
POTION_POWER = "potion_power"
KNOW_POTIONS = "know_potions"
SENSE_TREASURE = "sense_treasure"
FURY = "fury"
BACKSTAB = "backstab"
MARTIAL_ARTS = "martial_arts"
HOLY_BANE = "holy_bane"
STONE_SKIN = "stone_skin"
RELENTLESS = "relentless"
FREE_REWIND_EVERY = "free_rewind_every"
PEEK_BONUS = "peek_bonus"
SAND_REFILL_PENALTY = "sand_refill_penalty"
BLOOD_COST_PCT = "blood_cost_pct"
BOMB_BONUS = "bomb_bonus"
MUTATIONS = "mutations"
VENOM_BITE = "venom_bite"
QUICK_ABILITIES = "quick_abilities"
DODGE_CRIT = "dodge_crit"
ELUSIVE = "elusive"
MOMENTUM = "momentum"
FIRE_SKIN = "fire_skin"
STONE_STANCE = "stone_stance"
REWIND_HASTE = "rewind_haste"
INACCURATE = "inaccurate"
FRAIL = "frail"
TWO_HAND_CLUMSY = "two_hand_clumsy"
NO_VAMPIRIC = "no_vampiric"
NO_DEMONIC = "no_demonic"
NO_HEAVENLY = "no_heavenly"
BLOOD_MAGIC = "blood_magic"
WEAPON_SETS = "weapon_sets"
RECKLESS = "reckless"
RECKLESS_HARM = "reckless_harm"
CROWDED = "crowded"
LONELY = "lonely"
VENGEFUL = "vengeful"
GUARDIAN = "guardian"
MENDING = "mending"
OVERFLOWING = "overflowing"
THIRSTY = "thirsty"
SMOKY = "smoky"
FADING = "fading"
SLIPPERY = "slippery"
WINDSWEPT = "windswept"
THRIFTY = "thrifty"
CLEANSING = "cleansing"
FORTIFYING = "fortifying"
BRACED = "braced"
EAGER = "eager"
MERCILESS = "merciless"
HUNGRY = "hungry"
SILENT = "silent"
PIERCING = "piercing"
RETURNING = "returning"
STEADY = "steady"
ANSWERING = "answering"
MIRRORED = "mirrored"
RALLYING = "rallying"
STUBBORN = "stubborn"
WATCHFUL = "watchful"
CLEAR_HEADED = "clear_headed"
THOUGHTFUL = "thoughtful"
QUICK_HANDED = "quick_handed"
CRUSHING = "crushing"
FLURRYING = "flurrying"
SPRINGING = "springing"
SURE_FOOTED = "sure_footed"
SOFT = "soft"
RHYTHM = "rhythm"
SUNDER = "sunder"
ZWERCHHAU = "zwerchhau"
FOLLOW_UP = "follow_up"
COATED_KUNAI = "coated_kunai"
CRUEL_VENOM = "cruel_venom"
SPREADING_VENOM = "spreading_venom"

MOD_KEYS: frozenset[str] = frozenset(
    value for name, value in dict(globals()).items() if name.isupper() and isinstance(value, str)
)

RESIST_BY_ELEMENT: dict[str, str] = {
    "fire": RESIST_FIRE,
    "frost": RESIST_FROST,
    "storm": RESIST_STORM,
    "venom": RESIST_VENOM,
}
