"""
Classes or Structs:
    DecorType: Integer enum of the cosmetic details painted on floor tiles.

Purpose:
    This module names the cosmetic decoration layer of a level.
    Ash, bones, cracks, moss and scorch marks make floors look lived in.
    Decor never affects movement or sight.

Description:
    DecorType is an IntEnum stored in the map's decor array.
    Vaults place bones and ash, and the scatterer adds the biome's decor at random.
    The tile painter turns each value into a translucent overlay.
"""

from __future__ import annotations

from enum import IntEnum


class DecorType(IntEnum):
    NONE = 0
    ASH = 1
    BONES = 2
    CRACK = 3
    SCORCH = 4
    MOSS = 5
    CANDLES = 6
    ROSES = 7
    CLOTH = 8
    BLOOD = 9
    BEDROLL = 10
    COBWEB = 11
    SLIME = 12
