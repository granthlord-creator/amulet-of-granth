"""
Classes or Structs:
    None

Purpose:
    Every ability that the hero can be seen doing has a move here.
    Abilities that look alike share one, such as all the ways of raising a guard.
    Whatever is missing keeps the common swing, shot or cast.

Description:
    ABILITY_MOTIONS is a plain table from the key of an ability to a Motion.
    AbilityFeedback starts the motion when the ability is used.
    Gifts of the gods are in it too, next to the abilities of the classes.
"""

from __future__ import annotations

from aog.rendering.puppets import Motion

ABILITY_MOTIONS: dict[str, Motion] = {
    "cleave": Motion.SPIN,
    "elemental_burst": Motion.SPIN,
    **dict.fromkeys(("skullsplitter", "execute", "set_the_anvil"), Motion.SMASH),
    "lunge": Motion.THRUST,
    "shield_bash": Motion.BASH,
    **dict.fromkeys(("pressure_point", "stone_breaker", "disarm", "forget"), Motion.PALM),
    "hundred_palms": Motion.FLURRY,
    **dict.fromkeys(("leap", "disengage"), Motion.LEAP),
    **dict.fromkeys(("shadowstep", "empty_step", "day_that_was"), Motion.STEP),
    **dict.fromkeys(
        ("brace", "aegis", "shield_of_faith", "absorb", "flowing_water", "temper"),
        Motion.GUARD,
    ),
    **dict.fromkeys(
        ("blood_call", "blood_terror", "rampage", "shrug_off", "duel", "encore"), Motion.ROAR
    ),
    **dict.fromkeys(("tell_the_story", "walk_it_off"), Motion.ROAR),
    "throw": Motion.HEAVE,
    "weapon_throw": Motion.HURL,
    "switch": Motion.DRAW,
    **dict.fromkeys(
        ("lay_on_hands", "distill", "field_brew", "mutagen", "poisoned_blade", "supper"),
        Motion.TEND,
    ),
    **dict.fromkeys(("crimson_veil", "leave_a_light"), Motion.TEND),
    "volley": Motion.RAIN,
    **dict.fromkeys(("pinning_shot", "ricochet", "driving_shot"), Motion.SHOOT),
}
