"""
Classes or Structs:
    None (constants for drawn effects).

Purpose:
    This module holds the names and timings of the drawn effects.
    Art is drawn on a grid of sixteen pixels per tile and played at a fixed pace.
    Keeping the numbers here lets an artist tune the feel in one place.

Description:
    ART_FPS is the frame rate the sheets were drawn for, and ART_SCALE one art pixel on the screen.
    FLIGHT_PACE is the time a missile needs per tile, and STAIN_LIMIT caps the blood on a floor.
    The anchor and layer names match the strings in effects.json.
"""

from __future__ import annotations

ART_FPS = 20
ART_SCALE = 2
FLIGHT_PACE = 0.03
FLIGHT_LIMIT = 0.24
BOMB_PACE = 0.045
BOMB_LIFT = 30.0
STAIN_LIMIT = 70
FALLEN_TIME = 0.22

CASTER = "caster"
TARGET = "target"
VICTIM = "victim"
PREVIOUS = "previous"
FLIGHT = "flight"
LINE = "line"
AURA = "aura"
ZONE = "zone"
GROUND = "ground"
OVER = "over"

GORE_LIGHT = "gore_light"
GORE_CRIT = "gore_crit"
GORE_DEATH = "gore_death"
