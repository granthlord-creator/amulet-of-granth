"""
Classes or Structs:
    None

Purpose:
    This module holds the tuning numbers of the lighting pass.
    Brightness, reach and flicker decide how gloomy or cosy a floor feels.
    Keeping them together makes the mood easy to tune.

Description:
    The light map is LIGHT_SCALE times smaller than the screen and NEUTRAL means unchanged colour.
    Values above NEUTRAL brighten the picture and values below it darken the picture.
    Reaches are measured in tiles, and rates are in seconds of the frame clock.
"""

from __future__ import annotations

from aog.rendering.constants import TILE

LIGHT_SCALE = 4
CELLS = TILE // LIGHT_SCALE
NEUTRAL = 128

HERO_REACH = 9.5
TORCH_REACH = 6
EMBER_REACH = 2
STAIRS_REACH = 3
CRYSTAL_REACH = 3
CANDLE_REACH = 2
CAMPFIRE_REACH = 5
PROJECTILE_REACH = 3.2
BURNING_REACH = 2.8
ECHO_REACH = 3.0
ITEM_REACH = 1.4
CHAMPION_REACH = 4.5
CHAMPION_RANGE = 15

EMBER_LIGHT = (60, 22, 8)
STAIRS_DOWN_LIGHT = (66, 48, 18)
STAIRS_UP_LIGHT = (22, 46, 62)
CRYSTAL_LIGHT = (24, 52, 74)
CANDLE_LIGHT = (64, 42, 18)
CAMPFIRE_LIGHT = (104, 58, 20)
ECHO_LIGHT = (24, 62, 84)
BURNING_LIGHT = (110, 58, 18)
ITEM_LIGHT = (40, 36, 26)
CHAMPION_LIGHT = (26, 84, 180)

FLICKER_STEPS = 16
HERO_FLICKER = 0.03
TORCH_FLICKER = 0.12
EMBER_FLICKER = 0.3
CANDLE_FLICKER = 0.1

REMEMBERED_LEVEL = 0.36
SIGHT_FADE_RATE = 14.0
TORCH_SPACING = 6
