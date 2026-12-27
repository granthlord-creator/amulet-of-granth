"""
Classes or Structs:
    None

Purpose:
    This module holds the screen and tile measurements used by every renderer.
    Window size, frame rate and tile size must agree across the camera, the HUD and the sprites.
    Changing them here changes them everywhere.

Description:
    SCREEN_WIDTH and SCREEN_HEIGHT give the logical window size, scaled by pygame to the real
    window.
    TILE is the on-screen size of a map tile and CANVAS is the size of the pixel-art canvas.
    BACKGROUND matches the fog colour, and the shared palette names the interface colours.
"""

from __future__ import annotations

SCREEN_WIDTH = 1280
SCREEN_HEIGHT = 720
FPS = 60
TILE = 32
CANVAS = 16
BACKGROUND = (6, 4, 10)
DEEP_WALL = (14, 12, 18)
OUTLINE = (14, 10, 18)
SKIN = (222, 180, 140)
FONT_SCALES = ((26, 2), (36, 3), (56, 4), (80, 6), (999, 8))
SHADOW = (0, 0, 0)

GOLD = (240, 200, 90)
WHITE = (240, 236, 228)
GREY = (150, 145, 140)
RED = (220, 60, 50)
GREEN = (90, 210, 110)
CYAN = (120, 210, 255)
PURPLE = (200, 120, 255)
CHAMPION_BLUE = (70, 160, 255)
