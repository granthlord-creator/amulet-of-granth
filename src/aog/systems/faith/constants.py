"""
Classes or Structs:
    None

Purpose:
    This module keeps every number of the faith rules in one place.
    All gods share these numbers, so one change retunes the pace of all of them.
    Deed keys are named here once, so rules and data can't drift apart.

Description:
    Tiers map to the Favour they are worth and how often they count on each floor.
    A limit of zero means that there is none.
    The names of the deeds match those in gods json.
"""

from __future__ import annotations

MAX_FAVOUR = 100
MIN_FAVOUR = -50
JOIN_FAVOUR = 10
# Somebody who joins a first god in the temple comes late, so they start higher.
TEMPLE_FAVOUR = 25
PORTAL = "portal"
PALADIN = "paladin"
PALADIN_FAVOUR = 20
PASSIVE_FAVOUR = 10
WRATH_AT = -25
FORGIVEN_FAVOUR = 0
LIKE, LOVE, DISLIKE, HATE = "like", "love", "dislike", "hate"
FAVOUR: dict[str, int] = {LIKE: 1, LOVE: 3, DISLIKE: -2, HATE: -25}
PER_FLOOR: dict[str, int] = {LIKE: 4, LOVE: 1, DISLIKE: 2, HATE: 0}

GORRUM, HUSH, VESHKA, ALDREN = "gorrum", "hush", "veshka", "aldren"
OZMUND, HROTH, ULLA, TAMSIN = "ozmund", "hroth", "ulla", "tamsin"

# Everything a god can have an opinion about.
CROWDED_KILL = "crowded_kill"
CHAMPION_BEATEN = "champion_beaten"
CROWD_BEATEN = "crowd_beaten"
UNNOTICED_KILL = "unnoticed_kill"
SLEEPER_SPARED = "sleeper_spared"
UNSEEN_FLOOR = "unseen_floor"
LOUD_NOISE = "loud_noise"
FLEE = "flee"
BETTER_MATERIAL = "better_material"
OFFERING = "offering"
GEAR_ENCHANTED = "gear_enchanted"
UNUSED_ENCHANT = "unused_enchant"
TRANSFER_READ = "transfer_read"
WITHERED_KILL = "withered_kill"
SELF_HEALED = "self_healed"
FULL_HEALTH = "full_health"
FLEEING_KILL = "fleeing_kill"
FIRE_KILL = "fire_kill"
UNDEAD_KILL = "undead_kill"
FAIR_FIGHT = "fair_fight"
CHAMPION_FACED = "champion_faced"
UNAWARE_KILL = "unaware_kill"
SLEEPER_KILL = "sleeper_kill"
FIRST_USE = "first_use"
VARIED_FIGHT = "varied_fight"
POWER_LEARNED = "power_learned"
UNREAD_SCROLL = "unread_scroll"
REPEATED_POWER = "repeated_power"
BLOODIED_WIN = "bloodied_win"
HEAVY_BLOW = "heavy_blow"
CHAMPION_BLOODIED = "champion_bloodied"
POTION_IN_FIGHT = "potion_in_fight"
EARLY_REST = "early_rest"
REWOUND = "rewound"
WENT_BACK = "went_back"
NARROW_REWIND = "narrow_rewind"
SANDS_UNUSED = "sands_unused"
WORSE_REWIND = "worse_rewind"
DEEDS = frozenset(
    {
        *(CROWDED_KILL, CHAMPION_BEATEN, CROWD_BEATEN, UNNOTICED_KILL, SLEEPER_SPARED),
        *(UNSEEN_FLOOR, LOUD_NOISE, FLEE),
        *(BETTER_MATERIAL, OFFERING, GEAR_ENCHANTED, UNUSED_ENCHANT, TRANSFER_READ),
        *(WITHERED_KILL, SELF_HEALED, FULL_HEALTH, FLEEING_KILL, FIRE_KILL),
        *(UNDEAD_KILL, FAIR_FIGHT, CHAMPION_FACED, UNAWARE_KILL, SLEEPER_KILL),
        *(FIRST_USE, VARIED_FIGHT, POWER_LEARNED, UNREAD_SCROLL, REPEATED_POWER),
        *(BLOODIED_WIN, HEAVY_BLOW, CHAMPION_BLOODIED, POTION_IN_FIGHT, EARLY_REST),
        *(REWOUND, WENT_BACK, NARROW_REWIND, SANDS_UNUSED, WORSE_REWIND),
    }
)

CROWDED = 2
CROWD = 4
FAIR_FOES = 2
NOTICED_SHARE = 3
FIGHT_OVER_TURNS = 3
SHOWMAN_MAX_PCT = 15
UNDEAD_PER_FLOOR = 2
VARIED_USES = 3
REPEATS_HATED = 4
HEAVY_BLOW_PART = 4

DUEL = "duel"
DUEL_TURNS = 5
DUEL_RANGE = 8
SILENCE = "silence"
SILENCE_TURNS = 5
SILENCE_RANGE = 8
SILENCE_RADIUS = 2
NOISE_SCROLL = "scroll_noise"
TRANSFER_SCROLL = "scroll_transfer"
HEALING_POTION = "potion_healing"
ENCHANT_SCROLLS = frozenset(
    {"scroll_enchant_weapon", "scroll_enchant_armor", "scroll_enchantment"}
)

FRESH_FLOORS = 2
FRESH_PCT = 20
ANVIL = "set_the_anvil"
ANVIL_RANGE = 5
ANVIL_TURNS = 8
ANVIL_PCT = 50
TEMPER = "temper"
TEMPER_TURNS = 8
TEMPER_DEFENSE = 3
TEMPER_MAX = 5
FORGET = "forget"
FORGET_RANGE = 6
FORGETFUL = "forgetful"
FORGETFUL_TURNS = 4
REDCAP = "redcap"
REDCAP_KILLS = 5
REDCAP_HEAL_PCT = 6
SUPPER = "supper"
SUPPER_TURNS = 5
SUPPER_PCT = 25
THICKET = "thicket"
THICKET_RANGE = 6
THICKET_TURNS = 6
THICKET_REACH = 2
THICKET_POWER = 60
THICKET_BLEED = 2
CANDLE_PART = 3
FLARE = "flare"
FLARE_RADIUS = 4
FLARE_TURNS = 2
FLARE_BOSS_TURNS = 1
CANDLE = "leave_a_light"
CANDLE_RANGE = 5
CANDLE_TURNS = 10
CANDLE_LURE = 10
NEW_IDEA_PCT = 25
NEVER_MIND = "never_mind"
FOOTNOTE = "footnote"
ENCORE = "encore"
ENCORE_RANGE = 8
ENCORE_TURNS = 3
SCAR_PART = 5
SCAR_PCT = 10
MAX_SCARS = 3
WALK_IT_OFF = "walk_it_off"
TELL_THE_STORY = "tell_the_story"
STORY_RADIUS = 3
STORY_TURNS = 3
STORY_CHAMPION_TURNS = 1
GIVE_IT_BACK = "give_it_back"
GIVE_BACK_RANGE = 8
LEND = "lend_me_tomorrow"
LENT = "lent"
LENT_TURNS = 2
OWED = "owed"
OWED_TURNS = 5

# The small punishments that follow every hated deed.
SULKING = "sulking"
MIXED_UP = "mixed_up"
BELLED = "belled"
OVERFED = "overfed"
DIMMED = "dimmed"
UNHEALED = "unhealed"
SCOLD_TURNS = 20
OVERFED_TURNS = 8
DIMMED_SIGHT = 3
BOO_REACH = 15
DARK_SIGHT = 4
LEAST_SIGHT = 3
WRATH_ROOT_TURNS = 3
GUEST_DISTANCE = (7, 14)

# Equipment for the devout.
RELIC_FAVOUR = 60
RELIC = "relic"
GAGGED = "gagged"
GAG_TURNS = 3
FACE_TURNS = 2
APRON = "apron"
APRON_TURNS = 5
PRICKS = 3
PRICK_BLEED = 2
WATCH_RADIUS = 5
SLEEPLESS_BURN = 5
SLEEPLESS_BURN_TURNS = 3
SLEEPLESS_HOLD = 1
DOG_EAR_TURNS = 2
CHAMPIONS_BELT_MAX = 30
BANDAGE_PART = 4
SHAWL_PCT = 20
# The last gifts, for the chosen.
LAST_FAVOUR = 80
FINISHED = "finished"
UNWITNESSED = "unwitnessed"
UNWITNESSED_TURNS = 99
SECOND_HELPING = "second_helping"
HELPING_PART = 4
OVATION = "ovation"
OVATION_TURNS = 5
OVATION_FOES = 3
OVATION_GIFTS = ("potion_healing", "potion_haste", "potion_might", "potion_stoneskin")
ONE_MORE_SCAR = "one_more_scar"
DAWN = "dawn"
DAWN_TURNS = 10
DAWN_BURN = 5
FIRST_SPELL = "first_spell"
FIRST_SPELL_TURNS = 3
DAY_THAT_WAS = "day_that_was"
DAYS_BACK = 10
