"""
Classes or Structs:
    None (constants of the echo package).

Purpose:
    This module keeps the numbers of all class Echoes in one place.
    The Echo rules, the interface texts and the tests share them.
    Balancing an Echo therefore never needs a change in its rules.

Description:
    Percentages are whole numbers out of one hundred, and durations are counted in turns.
    The buff names match the entries of the shared BUFFS and MONSTER_BUFFS tables.
    FUSIONS names the spell of every pair of elements, which are the keys of spells json.
"""

from __future__ import annotations

from aog.core.types import Color

FULL_POWER = 100
STAND_TURNS = 3

# Warrior
DOOMED, DEAD_MAN = "doomed", "dead_man"
DEAD_MAN_BLOW_PCT = 50
FINAL_TRIES = 3

# Rogue
FALL_GUY_TURNS = 5
HIDDEN_TURNS = 3
FALL_GUY_PACE = 2
FALL_GUY_REACH = 12
LOUD_REACH = 12
LAUGH_TURNS = 5

# Berserker
ERASED_WOUNDS = "erased_wounds"
ERASED_TURNS, LONG_ERASED_TURNS = 5, 8
ROAR_TILES, ROAR_TURNS = 2, 1

# Paladin
LIGHT_BRIDGE = "light_bridge"
BRIDGE_STRENGTH = 2

# Monk
MOST_COPIES = 3
KICK_REACH = 8
CRASH_POWER = 0.5
CRASH_TURNS = 1

# Ranger
TOMORROW = "tomorrow"
STEADY, SURE = 1, 2
MARKED_LATER = "marked_later"
# The turn of the hit counts too, so this leaves three more turns to shoot.
MARKED_TURNS = 4
SPLIT_SHARE = 50
BARB_TURNS = 1

# Alchemist
LIVING_FLASK = "alchemist"
FLASK_TURNS = 3
FLASK_RADIUS = 2
ACID_MIX, TAR_MIX, FIRE_MIX, STONE_MIX = "acid", "tar", "fire", "stone"
MIX_TURNS = 2
FIRE_PCT = 50
GRAND_FACTOR = 2
SPLINTER_POWER = 3
BATCH = 3
FLASK_COLORS: dict[str, Color] = {
    ACID_MIX: (170, 230, 60),
    TAR_MIX: (110, 92, 130),
    FIRE_MIX: (255, 150, 60),
    STONE_MIX: (180, 184, 196),
}

# Blood Warlock
BURST_POWER = 8
BURST_RADIUS, WIDE_BURST_RADIUS = 2, 3
BURST_HEAL_PCT = 50
BLOOD_COLOR: Color = (220, 40, 70)

# Elementalist
FUSIONS: dict[frozenset[str], str] = {
    frozenset({"frost", "earth"}): "glacier_shell",
    frozenset({"fire", "earth"}): "magma_shell",
    frozenset({"fire", "lightning"}): "plasma_storm",
    frozenset({"frost", "wind"}): "polar_gale",
    frozenset({"earth", "wind"}): "sandstorm",
    frozenset({"lightning", "frost"}): "static_frost",
    frozenset({"lightning", "wind"}): "tempest",
    frozenset({"fire", "frost"}): "thermal_shock",
    frozenset({"lightning", "earth"}): "thunder_ward",
    frozenset({"fire", "wind"}): "wildfire",
}
