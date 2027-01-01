"""
Classes or Structs:
    StatusLook: The particles that show a status the moment it starts.

Purpose:
    This module replaces the words that used to float over a creature with a picture.
    Ice splinters, roots throw earth and a curse sends up violet sparks.
    Only a few events that no picture can explain, such as a theft, still have words.

Description:
    STATUS_LOOKS maps a status key to its look, and look_of falls back to plain magic.
    STATUS_WORDS lists the events that keep their words, with their colour.
    The lasting look of a status is drawn by the ailments package instead.
"""

from __future__ import annotations

from dataclasses import dataclass

from aog.core.types import Color
from aog.effects.constants import BLEED_COLOR, POISON_COLOR
from aog.effects.particle_style import ParticleStyle
from aog.effects.particle_styles import (
    BOLT_SPARK,
    BUBBLE,
    CHIP,
    EMBER,
    GORE,
    GUST,
    MAGIC,
    SHARD,
    SMOKE,
    SPARK_STREAK,
)
from aog.rendering.constants import CYAN, GOLD, GREEN, GREY, PURPLE, RED

STEEL: Color = (200, 210, 225)
FLAME: Color = (255, 140, 60)


@dataclass(frozen=True, slots=True)
class StatusLook:
    style: ParticleStyle
    color: Color
    count: int = 12
    jolt: bool = False


PLAIN_LOOK = StatusLook(MAGIC, CYAN)
ICE_BREAKS = StatusLook(SHARD, CYAN, 18)
SHOCK = StatusLook(BOLT_SPARK, GOLD, 14, jolt=True)
STARS = StatusLook(SPARK_STREAK, GOLD, 10)
TOXIN = StatusLook(BUBBLE, POISON_COLOR)
WOUND = StatusLook(GORE, BLEED_COLOR, 10)
RUBBLE = StatusLook(CHIP, GREY, 14)
WIND = StatusLook(GUST, CYAN, 14)
CURSE = StatusLook(MAGIC, PURPLE, 14)
FURY = StatusLook(EMBER, RED, 16)
BLESSING = StatusLook(MAGIC, GOLD, 14)
METAL = StatusLook(SPARK_STREAK, STEEL, 12)
PUFF = StatusLook(SMOKE, GREY, 8)

STATUS_LOOKS: dict[str, StatusLook] = {
    "frozen": ICE_BREAKS,
    "slowed": StatusLook(SHARD, CYAN, 7),
    "sloth": StatusLook(SHARD, CYAN, 7),
    "shocked": SHOCK,
    "stunned": STARS,
    "burn": StatusLook(EMBER, FLAME, 16),
    "enraged": FURY,
    "rampage": FURY,
    "goaded": FURY,
    "might": FURY,
    **dict.fromkeys(("poison", "poison_dot", "venom", "rot"), TOXIN),
    **dict.fromkeys(("blade_poison", "poisoned_blade"), TOXIN),
    **dict.fromkeys(("bleed", "blood", "rend"), WOUND),
    "blood_curse": StatusLook(GORE, BLEED_COLOR, 14),
    **dict.fromkeys(("rooted", "grasped", "petrified", "collapsed", "risen"), RUBBLE),
    **dict.fromkeys(("haste", "hasted", "light_feet", "flowing_water", "fleeing"), WIND),
    **dict.fromkeys(("hex", "terrified", "fear", "weakened", "pressured", "ambush"), CURSE),
    **dict.fromkeys(("absorb", "absorbed", "arcane"), CURSE),
    **dict.fromkeys(("chained", "shield_of_faith", "faith_held", "retribution"), BLESSING),
    **dict.fromkeys(("blinded", "shrug_off", "keen_moment"), BLESSING),
    **dict.fromkeys(("stoneskin", "brace", "brace_firm", "shielded", "sheltered"), METAL),
    **dict.fromkeys(("sundered", "disarmed", "zwerchhau", "opening_blow"), METAL),
    **dict.fromkeys(("melted", "mutagen", "split"), StatusLook(BUBBLE, GREEN, 14)),
    **dict.fromkeys(("temper", "sulking"), StatusLook(EMBER, FLAME, 18)),
    **dict.fromkeys(("supper", "redcap", "scolded_veshka"), StatusLook(BUBBLE, GREEN, 14)),
    **dict.fromkeys(("flare", "candle"), StatusLook(SPARK_STREAK, GOLD, 16)),
    **dict.fromkeys(("tell_the_story", "duel", "encore"), FURY),
    **dict.fromkeys(("forget", "never_mind"), CURSE),
    **dict.fromkeys(("lend_me_tomorrow", "walk_it_off"), BLESSING),
    "give_it_back": CURSE,
    **dict.fromkeys(("finished", "ovation", "dawn", "relic"), StatusLook(SPARK_STREAK, GOLD, 30)),
    **dict.fromkeys(("first_spell", "day_that_was", "gagged", "unwitnessed"), CURSE),
    "one_more_scar": FURY,
    "offering": StatusLook(EMBER, FLAME, 20),
    **dict.fromkeys(("hidden", "decoyed", "fizzle", "escaped"), PUFF),
}
STATUS_WORDS: dict[str, tuple[str, Color]] = {
    "fizzle": ("Fizzle", GREY),
    "stolen": ("Stolen!", RED),
    "sand_stolen": ("Time Sand stolen!", GOLD),
    "escaped": ("Escaped!", RED),
}


def look_of(status: str) -> StatusLook:
    return STATUS_LOOKS.get(status, PLAIN_LOOK)
