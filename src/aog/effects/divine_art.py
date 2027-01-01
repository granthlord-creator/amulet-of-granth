"""
Classes or Structs:
    None

Purpose:
    This module lists how the drawn effects of the gods are attached to the world.
    Some fall on a tile, some surround the hero and some mark a victim.
    Keeping them together lets a new divine power get its picture in one place.

Description:
    The keys are the ability keys of the faith package.
    AbilityFeedback, FaithFeedback and the renderers read these sets.
    The module holds only constants.
"""

from __future__ import annotations

from aog.systems.faith import constants as c

DIVINE_ON_TILE = frozenset(
    {c.ANVIL, c.SILENCE, c.THICKET, c.CANDLE, c.ENCORE}
)
DIVINE_ON_VICTIM = frozenset(
    {c.FORGET, c.FLARE, c.NEVER_MIND, c.DUEL, c.TELL_THE_STORY, c.GIVE_IT_BACK}
)
DIVINE_ON_HERO = frozenset(
    {
        *(c.TEMPER, c.SUPPER, c.FOOTNOTE, c.WALK_IT_OFF, c.LEND),
        *(c.DAWN, c.FIRST_SPELL, c.DAY_THAT_WAS),
    }
)
DIVINE_POWERS = DIVINE_ON_TILE | DIVINE_ON_VICTIM | DIVINE_ON_HERO
# Blessings that stay around the hero for as long as they last.
DIVINE_AURAS = (c.TEMPER, c.SUPPER, c.DUEL, c.LENT, c.DAWN, c.FIRST_SPELL, c.OVATION)
# Last gifts that come by themselves.
SELF_GIVEN = frozenset({c.FINISHED, c.UNWITNESSED, c.OVATION, c.ONE_MORE_SCAR})
LENT_ART = {c.LENT: c.LEND}
GRACE = "grace_"
GODS = (c.GORRUM, c.HUSH, c.VESHKA, c.ALDREN, c.OZMUND, c.HROTH, c.ULLA, c.TAMSIN)
# What comes from above is never cut off by a wall behind it.
DIVINE_FROM_THE_SKY = frozenset(
    {
        *(c.ANVIL, c.CANDLE, c.DUEL, c.ENCORE, c.DAWN, c.FIRST_SPELL, *SELF_GIVEN),
        *(f"{mood}{god}" for god in GODS for mood in (GRACE, "wrath_")),
    }
)
