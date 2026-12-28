"""
Classes or Structs:
    None

Purpose:
    This module lists the fixed vocabularies that content and rules share.
    Attribute names, equipment slots, item kinds and behaviours must be spelled the same everywhere.
    Keeping them here stops typos from silently creating new slots or stats.

Description:
    STATS and STAT_NAMES list the five attributes and their display names.
    SLOTS lists the twelve equipment slots in character-sheet order, ammunition last.
    KIND_SLOTS maps item kinds to their slots, and the launcher tables name bows and crossbows.
"""

from __future__ import annotations

STATS: tuple[str, ...] = ("str", "vit", "dex", "int", "spd")
STAT_NAMES: dict[str, str] = {
    "str": "Strength",
    "vit": "Vitality",
    "dex": "Dexterity",
    "int": "Intelligence",
    "spd": "Speed",
}

SHOOTER, COWARD, CALLER = "shooter", "coward", "caller"
PROTECTOR, HELPER, THIEF = "protector", "helper", "thief"
TROLL_KING = "troll_king"
QUEEN = "queen"
FLUTTER, SPLITTER, BOMBER, MENDER = "flutter", "splitter", "bomber", "mender"
CHARGER, SLAMMER, RISER = "charger", "slammer", "riser"
TOLLER, FEEDER, PHASER = "toller", "feeder", "phaser"
NETTER, WEAVER, MOURNER = "netter", "weaver", "mourner"
COLLECTOR, TWIN = "collector", "twin"
GRAVE_TWIN = "grave_twin"
BEHAVIOURS: frozenset[str] = frozenset(
    {
        SHOOTER,
        COWARD,
        CALLER,
        PROTECTOR,
        HELPER,
        THIEF,
        TROLL_KING,
        QUEEN,
        FLUTTER,
        SPLITTER,
        BOMBER,
        MENDER,
        CHARGER,
        SLAMMER,
        RISER,
        TOLLER,
        FEEDER,
        PHASER,
        NETTER,
        WEAVER,
        MOURNER,
        COLLECTOR,
        TWIN,
    }
)

GUARDING, SLEEPING, PATROLLING = "guarding", "sleeping", "patrolling"
WORKING, ARGUING = "working", "arguing"
PASTIMES: tuple[str, ...] = (GUARDING, SLEEPING, PATROLLING, WORKING, ARGUING)

LEVEL_UP_STATS: tuple[str, ...] = ("str", "vit", "dex", "int")

SLOTS: tuple[str, ...] = (
    "helmet",
    "amulet",
    "cape",
    "armor",
    "gloves",
    "belt",
    "boots",
    "ring1",
    "ring2",
    "hand1",
    "hand2",
    "ammo",
)
SLOT_NAMES: dict[str, str] = {
    "helmet": "Helmet",
    "amulet": "Amulet",
    "cape": "Cape",
    "armor": "Armor",
    "gloves": "Gloves",
    "belt": "Belt",
    "boots": "Boots",
    "ring1": "Ring",
    "ring2": "Ring",
    "hand1": "Main hand",
    "hand2": "Off hand",
    "ammo": "Ammo",
}
RESIST_NAMES: dict[str, str] = {
    "fire": "Fire",
    "frost": "Frost",
    "storm": "Lightning",
    "venom": "Venom",
}
OPPOSITES: dict[str, str] = {"fire": "frost", "frost": "fire", "venom": "storm", "storm": "venom"}

HAND_SLOTS: tuple[str, ...] = ("hand1", "hand2")

CONSUMABLE_KINDS: tuple[str, ...] = ("scroll", "potion", "tome")
KIND_SLOTS: dict[str, tuple[str, ...]] = {
    "weapon": ("hand1", "hand2"),
    "offhand": ("hand2", "hand1"),
    "ring": ("ring1", "ring2"),
    "ammo": ("ammo",),
}
LAUNCHER_NAMES: dict[str, str] = {"bow": "Bow", "crossbow": "Crossbow"}
AMMO_NAMES: dict[str, str] = {"bow": "arrows", "crossbow": "bolts"}
