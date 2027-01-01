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
FRAIL_HP_PER_TWO_VIT = 3
BASE_CRIT = 5
MAX_CRIT = 50
MAX_DODGE = 40
MONSTER_CRIT = 5
BASE_SAND = 3
MIN_SPEED = 3
SIGHT_RADIUS = 9
DISTRACTED_PCT = 50
FIGHT_NOISE_RANGE = 5
WITNESS_RANGE = 5
PATROL_PACE = 2
PATROL_REST = 2
PATROL_PATIENCE = 3
TURNS_PER_LINE = 3
REGEN_EVERY = 20
REGEN_LIMIT_PCT = 50
REST_DREAMS = 1
MIN_REGEN_EVERY = 4
MONSTER_DROP_CHANCE = 0.065
BASE_MANA = 6
MANA_PER_INT = 3
MANA_PER_LEVEL = 2
MANA_REGEN_BASE = 6
MANA_REGEN_PER_INT = 1
MANA_REGEN_LEVELS = 2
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
ENCHANT_SPELL_POWER = 2
LIGHT_DEFENSE_MAX = 3
POISON_POTION_DAMAGE = 2
HERO_POISON_PCT = 50
POISON_DOSES = 2
POISON_POTION_KEY = "potion_poison"
FEAR_SCROLL_TURNS = 6
POISON_SCROLL_DAMAGE = 2
POISON_SCROLL_FLOORS = 4
POISON_SCROLL_TURNS = 6
POISON_SCROLL_REACH = 2

BUFFS: dict[str, BuffSpec] = {
    "haste": BuffSpec("Hasted", 15),
    "sloth": BuffSpec("Slowed", 10),
    "rooted": BuffSpec("Rooted", 2),
    "might": BuffSpec("Mighty", 20),
    "stoneskin": BuffSpec("Stoneskin", 20),
    "arcane": BuffSpec("Full of magic", 20),
    "hidden": BuffSpec("Hidden", 6),
    "brace": BuffSpec("Braced", 5),
    "duel": BuffSpec("In a duel", 5),
    "ambush": BuffSpec("Ready to ambush", 3),
    "poisoned_blade": BuffSpec("Poison-bladed", 1),
    "rampage": BuffSpec("Rampaging", 10),
    "shrug_off": BuffSpec("Shrugging it all off", 3),
    "shield_of_faith": BuffSpec("Shielded by faith", 4),
    "light_feet": BuffSpec("Light-footed", 3),
    "skirmish": BuffSpec("Ready for a quick shot", 1),
    "skirmish_rest": BuffSpec("Catching your breath", 3),
    "share_wounds": BuffSpec("Sharing your wounds", 4),
    "mutagen": BuffSpec("Mutated", 8),
    "crane_step": BuffSpec("Light as a crane", 1),
    "free_move": BuffSpec("Unstoppable", 1),
    "brace_firm": BuffSpec("Rooted to the spot", 5),
    "absorb": BuffSpec("Ready to absorb", 5),
    "opening_blow": BuffSpec("Ready to surprise", 1),
    "flowing_water": BuffSpec("Flowing like water", 3),
    "erased_wounds": BuffSpec("Feeling erased wounds", 5),
    "keen_moment": BuffSpec("Seeing an opening", 1),
    "stone_stance": BuffSpec("Still as stone", 1),
    "vengeful": BuffSpec("Out for revenge", 1),
    "slippery": BuffSpec("Slipping away", 1),
    "dug_in": BuffSpec("Dug in", 1),
    "springing": BuffSpec("Light on your feet", 1),
    "steady_aim": BuffSpec("Taking aim", 1),
    "riposte": BuffSpec("Ready to answer", 1),
    "quick_feet": BuffSpec("Quick on your feet", 1),
    "fist_step": BuffSpec("In the flow", 1),
    "vaulting": BuffSpec("Ready to vault back", 1),
    "ringing": BuffSpec("Ringing", 1),
    "focus": BuffSpec("Focused", 1),
    "studious": BuffSpec("Full of ideas", 1),
    "nervous": BuffSpec("Nervous", 1),
    "impatient": BuffSpec("Out of patience", 1),
    "tipsy": BuffSpec("Tipsy", 5),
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
    "temper": BuffSpec("Tempered", 8),
    "supper": BuffSpec("Eating", 5),
    "lent": BuffSpec("Ahead of time", 1),
    "owed": BuffSpec("In debt", 5),
    "sulking": BuffSpec("Armed with a sulking weapon", 20),
    "belled": BuffSpec("Ringing like a bell", 20),
    "overfed": BuffSpec("Overfed", 8),
    "dimmed": BuffSpec("Short-sighted", 20),
    "mixed_up": BuffSpec("Mixed up", 20),
    "unhealed": BuffSpec("Left to heal alone", 20),
    "apron": BuffSpec("Saving some for later", 5),
    "ovation": BuffSpec("Applauded", 5),
    "dawn": BuffSpec("Bright as day", 10),
    "first_spell": BuffSpec("Word-perfect", 3),
}
# These only start to recharge once their effect has ended.
LATE_RECHARGE: frozenset[str] = frozenset({"rampage"})
# These wait for their moment instead of running out.
WAITING_BUFFS: frozenset[str] = frozenset(
    {
        "poisoned_blade",
        "free_move",
        "crane_step",
        "opening_blow",
        "keen_moment",
        "stone_stance",
        "vengeful",
        "slippery",
        "dug_in",
        "springing",
        "steady_aim",
        "skirmish",
        "riposte",
        "quick_feet",
        "fist_step",
        "vaulting",
        "ringing",
        "focus",
        "studious",
        "nervous",
        "impatient",
        "lent",
    }
)
BUFF_BONUSES: dict[str, BuffBonus] = {
    "light_feet": BuffBonus(stats={"spd": 5}),
    "nervous": BuffBonus(stats={"spd": 2}),
    "tipsy": BuffBonus(damage_pct=25),
    "arcane": BuffBonus(spell_power=30),
    "stone_ward": BuffBonus(defense=15),
    "earthen_might": BuffBonus(stats={"str": 4}),
    "mountain_heart": BuffBonus(defense=9),
    "granite_form": BuffBonus(stats={"spd": -3}, defense=30, thorns=4),
    "blood_pact": BuffBonus(damage_pct=40),
    "bloodstone": BuffBonus(defense=24, thorns=4, lifesteal=4),
    "thornrot": BuffBonus(defense=9, thorns=6),
    "magma_shell": BuffBonus(defense=18, thorns=5),
    "thunder_ward": BuffBonus(defense=15, thorns=6),
    "weakened": BuffBonus(damage_pct=-25),
    "glacier_shell": BuffBonus(defense=24),
    "sulking": BuffBonus(damage_pct=-15),
}
MONSTER_BUFFS: dict[str, BuffSpec] = {
    "fear": BuffSpec("Afraid", 5),
    "terrified": BuffSpec("Terrified", 3),
    "blinded": BuffSpec("Blinded", 3),
    "falcon_mark": BuffSpec("Marked by the falcon", 10),
    "hex": BuffSpec("Hexed", 8),
    "slowed": BuffSpec("Slowed", 4),
    "frozen": BuffSpec("Frozen", 2),
    "hasted": BuffSpec("Hasted", 6),
    "rooted": BuffSpec("Rooted", 3),
    "drummed": BuffSpec("Driven by drums", 2),
    "mourned": BuffSpec("Driven by grief", 2),
    "scorched": BuffSpec("Scorched", 3),
    "goaded": BuffSpec("Goaded", 4),
    "melted": BuffSpec("Melted armour", 5),
    "sundered": BuffSpec("Broken armour", 4),
    "battered": BuffSpec("Battered armour", 2),
    "kindled": BuffSpec("Kindled", 3),
    "disarmed": BuffSpec("Disarmed", 5),
    "pressured": BuffSpec("Turned on its friends", 3),
    "numbed": BuffSpec("Numb arms", 5),
    "stone_proof": BuffSpec("Can't be turned to stone", 5),
    "chained": BuffSpec("Chained", 3),
    "spirit_ward": BuffSpec("Spirit-shielded", 4),
    "doomed": BuffSpec("Doomed", 4),
    "dead_man": BuffSpec("Already dead", 4),
    "forgetful": BuffSpec("Forgetful", 4),
}
MONSTER_SLOW_PCT = 40
MONSTER_HASTE_PCT = 50
DRUM_HASTE_PCT = 30
GRIEF_BLOW_PCT = 125
SHIELD_BLOCK_PCT = 50
SPIRIT_WARD = "spirit_ward"
SPIRIT_WARD_PCT = 40

RAMPAGE_DEFENSE = 9
RAMPAGE_FURY = 2
OPENING_BLOW_PCT = 50
STONE_SKIN_BASE = 5
MARTIAL_SPEED = 2
MARTIAL_DODGE = 10
MARTIAL_ATTACK_TIME = 80
BASE_CRIT_MULT = 200
BACKSTAB_CRIT_MULT = 125
HEX_DAMAGE_PCT = 30
HEX_BLEED = 2
MONSTER_BLEED_DAMAGE = 2
HEADBUTT_BASE = 4

STR_DAMAGE_PCT = 3
STR_FLAT_DIVISOR = 8
FINESSE_PCT_PER_TWO_DEX = 3
TECHNIQUE_PCT_PER_DEX = 3
FINESSE_STYLES: frozenset[str] = frozenset({"dagger"})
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

GUARD_BUFFS: dict[str, int] = {"brace": 40, "brace_firm": 20, "stone_stance": 30}
HOLY_GROUND_GUARD_PCT = 25
MOMENTUM_STEPS = 3
ELUSIVE_TURNS = 2
FIRE_SKIN_POWER = 2
FIRE_SKIN_TURNS = 3

LEVEL_UP_PERKS = False
PERK_EVERY_LEVELS = 3
MUTATION_EVERY_LEVELS = 5
BASE_PERK_CHOICES = 3
