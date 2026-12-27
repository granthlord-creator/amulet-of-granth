"""
Classes or Structs:
    None (constant definitions only).

Purpose:
    This module keeps every number and key of the Elementalist in one place.
    The numbers follow the table in docs/CLASS_PROGRESSION.md.
    Powers are base powers that Intelligence and level raise, like those of spells.

Description:
    ELEMENTS lists the five elements, which are also the names of their spell schools.
    MARK_PREFIX and an element together give the key of a mark among the buffs of an enemy.
    Turns count whole turns, and ranges count tiles.
"""

from __future__ import annotations

from aog.core.types import Color

ELEMENTS: tuple[str, ...] = ("fire", "frost", "lightning", "earth", "wind")
FIRE, FROST, LIGHTNING, EARTH, WIND = ELEMENTS
ELEMENT_COLORS: dict[str, Color] = {
    FIRE: (255, 138, 54),
    FROST: (126, 204, 255),
    LIGHTNING: (255, 232, 104),
    EARTH: (196, 152, 92),
    WIND: (164, 240, 206),
}
TALENT_PREFIX = "element_"
FORBIDDEN_SCHOOLS = frozenset({"blood", "poison"})

MARK_PREFIX = "mark_"
MARK_TURNS = 10
# On an enemy that has reacted this turn, and on one that can't be frozen or rooted again yet.
REACTED, SETTLED = "reacted", "settled"
SETTLED_TURNS = 4
FREEZE_TURNS = 1
ROOT_TURNS = 2
SLOWED_TURNS = 2
BLAST_POWER = 4
JUMP_POWER = 5
JUMP_RANGE = 3

BOLT, BURST = "elemental_bolt", "elemental_burst"
# The bolt is free, so it starts small: level needed, power, range in tiles.
BOLT_GROWTH = ((1, 2, 4), (5, 2, 5), (10, 3, 6), (15, 3, 7))
# Fast enough to cross its whole range before anybody can step aside.
BOLT_SPEED = 28
BOLT_PAYLOAD = "element_bolt_"
FORK_RANGE = 3
FORK_SHARE = 2
BURST_POWER = 5
BURN_POWER, BURN_TURNS = 2, 3
CHILL_TURNS = 3
PUSH_TILES = 2
SHOCKED = "shocked"

WALL = "elemental_wall"
WALL_POWER = 4
WALL_RANGE = 5
WALL_TURNS = 5
ABSORB, ABSORBED = "absorb", "absorbed"
ABSORB_SHARE = 4
PRIME_RANGE = 7
CONDUIT = "conduit"
CONDUIT_RANGE = 5
CONDUIT_TURNS = 8
CONDUIT_COLOR: Color = (197, 138, 255)
