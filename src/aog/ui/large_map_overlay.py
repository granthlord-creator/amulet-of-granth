"""
Classes or Structs:
    LargeMapOverlay: The floor map drawn across the whole screen.

Purpose:
    This module makes the map large enough to read and click comfortably.
    The minimap must stay small, so finding a room on it can be fiddly.
    The large map shows the same things and never reveals more than the minimap.

Description:
    LargeMapOverlay composes a MinimapPanel with a bigger plate, a title and a line of key hints.
    It exposes the panel's MapLayout, so clicks are read from exactly what was drawn.
    It draws on the main thread and reuses the terrain cache of its own panel.
"""

from __future__ import annotations

import numpy as np
import pygame

from aog.core.types import Point
from aog.ecs.world import World
from aog.ui.constants import LARGE_MAP_PLATE
from aog.ui.map_layout import MapLayout
from aog.ui.minimap_panel import MinimapPanel
from aog.ui.theme import UiTheme
from aog.ui.theme.close_button import CloseButton
from aog.ui.theme.constants import BODY, BRASS_LIGHT, MUTED

HINT = "Click to walk there, or move the cursor (Tab jumps) and press Enter"
CURSOR = 12


class LargeMapOverlay:
    def __init__(self, theme: UiTheme) -> None:
        self._theme = theme
        self._panel = MinimapPanel(theme, LARGE_MAP_PLATE)

    @staticmethod
    def layout(world: World) -> MapLayout:
        return MapLayout.fit(LARGE_MAP_PLATE, world.game_map.walkable.shape)

    @staticmethod
    def draw_cursor(screen: pygame.Surface, layout: MapLayout, tile: Point) -> None:
        frame = pygame.Rect(0, 0, layout.unit + CURSOR, layout.unit + CURSOR)
        frame.center = layout.center(tile)
        pygame.draw.rect(screen, BRASS_LIGHT, frame, 2)

    def draw(
        self,
        screen: pygame.Surface,
        world: World,
        explored: np.ndarray,
        revision: int,
        senses_items: bool,
    ) -> None:
        plate, text = LARGE_MAP_PLATE, self._theme.text
        self._theme.frames.dim(screen, (6, 5, 12, 240))
        title = f"{world.content.place_name(world.floor)}: {world.floor_state.name}"
        self._theme.headings.draw(screen, title, plate.centerx, plate.y - 44, 34)
        self._panel.draw(screen, world, explored, revision, senses_items)
        CloseButton.draw(screen, plate)
        y = plate.bottom + 12
        text.draw(screen, HINT, (plate.x + 4, y + 5), MUTED)
        used = self._theme.keys.width("map")
        self._theme.keys.draw(screen, "map", (plate.right - 60 - used, y))
        text.draw(screen, "Close", (plate.right - 52, y + 5), BODY)
