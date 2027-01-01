"""
Classes or Structs:
    None

Purpose:
    This module holds the tuning numbers for visual effects.
    Gravity, ring lifetimes and decay rates decide how punchy hits feel.
    Keeping them together makes the game feel easy to tune.

Description:
    PARTICLE_GRAVITY pulls burst particles down, and PARTICLE_DRAG slows them sideways.
    RING_LIFE is the default lifetime of a shock ring, also used to scale its growth.
    SHAKE_DECAY, TEXT_RISE and the hit and flash colours are read by the effect classes.
"""

from __future__ import annotations

PARTICLE_GRAVITY = 500.0
PARTICLE_DRAG = 3.0
PARTICLE_POOL_SIZE = 512
TEXT_RISE = 40.0
TEXT_LIFT = 16.0
RING_LIFE = 0.3
SHAKE_DECAY = 2.2
REWIND_FX_TIME = 0.35
PLAYER_BLOOD = (200, 30, 30)
SPARK = (255, 240, 200)
RING_COLOR = (255, 235, 190)
POISON_COLOR = (120, 230, 80)
THORNS_COLOR = (170, 220, 110)
BLEED_COLOR = (230, 40, 40)
SCROLL_DUST = (230, 210, 160)
PLUS_GLOW = (255, 240, 170)
FOG_COLOR = (170, 170, 180)
DEATH_SPARK = (255, 200, 120)

# Colours that a flash adds to the light map, where 128 is an unchanged picture.
FLASH_SHARE = 0.55
CRIT_FLASH = (120, 100, 60)
DEATH_FLASH = (70, 40, 24)
TELEPORT_FLASH = (90, 50, 130)
LEVEL_FLASH = (150, 120, 50)
REWIND_FLASH = (30, 90, 130)
HEAL_FLASH = (30, 90, 44)

# The light that an ability throws around the hero.
ABILITY_GLOWS = {
    "holy_ground": (255, 226, 130),
    "aegis": (255, 214, 120),
    "judgement": (255, 226, 130),
    "lay_on_hands": (255, 236, 170),
    "chains_of_light": (255, 214, 120),
    "shield_of_faith": (255, 226, 130),
    "rampage": (230, 70, 50),
    "blood_call": (220, 40, 50),
    "shrug_off": (240, 184, 144),
    "blood_curse": (200, 30, 50),
    "blood_harvest": (200, 30, 50),
    "flowing_water": (110, 190, 235),
    "falcon": (190, 160, 120),
    "disengage": (150, 190, 170),
    "crimson_veil": (210, 40, 60),
    "vein_rip": (230, 50, 60),
    "blood_terror": (150, 70, 190),
    "share_wounds": (220, 60, 90),
    "mutagen": (120, 200, 110),
    "field_brew": (110, 210, 120),
    "empty_step": (176, 150, 240),
    "hundred_palms": (240, 184, 144),
    "poisoned_blade": (120, 220, 90),
    "brace": (190, 200, 220),
    "absorb": (197, 138, 255),
    "conduit": (197, 138, 255),
    "duel": (255, 150, 70),
    "silence": (150, 170, 230),
    "set_the_anvil": (255, 150, 60),
    "temper": (255, 150, 60),
    "forget": (150, 170, 230),
    "supper": (140, 220, 100),
    "thicket": (90, 170, 80),
    "flare": (255, 244, 190),
    "leave_a_light": (255, 214, 110),
    "never_mind": (176, 126, 240),
    "footnote": (176, 126, 240),
    "encore": (255, 120, 80),
    "walk_it_off": (226, 104, 92),
    "dawn": (255, 226, 130),
    "first_spell": (190, 140, 245),
    "day_that_was": (200, 175, 236),
    "tell_the_story": (226, 60, 60),
    "give_it_back": (196, 170, 236),
    "lend_me_tomorrow": (230, 200, 120),
}
