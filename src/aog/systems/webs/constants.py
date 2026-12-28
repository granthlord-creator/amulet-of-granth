"""
Classes or Structs:
    None

Purpose:
    This module names the numbers behind spider webs.
    They are first drafts, so they sit together where they are easy to tune.
    Webs last until they burn or somebody has torn through them often enough.

Description:
    Turns are game turns and ranges are tiles.
    The colour is used for the tint and the particles of a web.
    FIRE_SCHOOL is the spell school that burns a web away.
"""

from __future__ import annotations

FIRE_SCHOOL = "fire"
WEB_COLOR = (206, 208, 224)
WEB_TURNS = 40
NEST_TURNS = 100_000
WEB_SLOW = 2
MOST_TILES = 3
NARROW = 3
NEST_REACH = 9
WEAVER_KIND = "cave_spider"
