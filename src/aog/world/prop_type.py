"""
Classes or Structs:
    PropType: The objects that can stand on a furniture or obstacle tile.

Purpose:
    This module names the things that tell the story of a place without a word.
    A coffin, a crate and an unfinished statue all block the way in the same manner.
    Only their pictures differ, so the terrain rules need no knowledge of them.

Description:
    PropType is an IntEnum stored in the GameMap's prop array beside the tile kind.
    A prop only counts where the tile is furniture or an obstacle.
    NONE leaves an obstacle to the biome's own style, such as a pillar.
"""

from enum import IntEnum


class PropType(IntEnum):
    NONE = 0
    COFFIN = 1
    CHAINED_COFFIN = 2
    ROYAL_COFFIN = 3
    PEW = 4
    PEW_MOURNER = 5
    FEAST_TABLE = 6
    CHAIR = 7
    GRAVESTONE = 8
    OPEN_GRAVE = 9
    STATUE = 10
    UNFINISHED_STATUE = 11
    HOUND_TOMB = 12
    ALTAR = 13
    CANDELABRUM = 14
    LANTERN = 15
    THRONE = 16
    ROYAL_GRAVE = 17
    CRATE = 18
    BARREL = 19
    TABLE = 20
    BED = 21
    CAMPFIRE = 22
    CAGE_BARS = 23
    WEAPON_RACK = 24
    BOOKSHELF = 25
    CAULDRON = 26
    URN = 27
    OFFERING_BOWL = 28
    LINEN_SHELF = 29
    SHOVEL = 30
    EMBALMING_TABLE = 31
    BROOM_AND_BUCKET = 32
    STALL = 33
    TENT = 34
    EGG_SAC = 35
    SKULL_HEAP = 36
    MERCHANT = 37


TALL_PROPS: frozenset[PropType] = frozenset(
    {
        PropType.STATUE,
        PropType.UNFINISHED_STATUE,
        PropType.BOOKSHELF,
        PropType.LINEN_SHELF,
    }
)
BURNING_PROPS: frozenset[PropType] = frozenset(
    {
        PropType.CANDELABRUM,
        PropType.LANTERN,
        PropType.ALTAR,
        PropType.FEAST_TABLE,
        PropType.CAULDRON,
        PropType.MERCHANT,
    }
)
