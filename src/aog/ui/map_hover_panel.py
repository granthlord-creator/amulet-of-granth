"""
Classes or Structs:
    MapHoverPanel: Shows the route to the spot under the mouse and the name of what is there.

Purpose:
    This module tells the player where a click on the map will take them.
    Map tiles are only a few pixels wide, so seeing the target first prevents wrong trips.
    Names of stairs, items and enemies save walking over just to look.

Description:
    MapHoverPanel draws dots along a route it is given and a Tooltip with a short name.
    It works for any MapLayout, so the minimap and the large map share it.
    It only draws on the main thread and decides nothing about where the hero can go.
"""

from __future__ import annotations

import pygame

from aog.core.types import Point
from aog.ui.map_layout import MapLayout
from aog.ui.theme.constants import BODY, OUTLINE, SAND
from aog.ui.tooltip import Tooltip

MIN_DOT = 2
TOOLTIP_OFFSET = (16, 12)


class MapHoverPanel:
    def __init__(self, tooltip: Tooltip) -> None:
        self._tooltip = tooltip

    def draw(
        self,
        screen: pygame.Surface,
        layout: MapLayout,
        route: tuple[Point, ...],
        name: str | None,
        mouse: tuple[int, int],
    ) -> None:
        dot = max(MIN_DOT, layout.unit // 3)
        for tile in route:
            x, y = layout.center(tile)
            screen.fill(SAND, (x - dot // 2, y - dot // 2, dot, dot))
        if route:
            pygame.draw.circle(screen, OUTLINE, layout.center(route[-1]), 6, 3)
            pygame.draw.circle(screen, SAND, layout.center(route[-1]), 5, 1)
        if name:
            anchor = (mouse[0] + TOOLTIP_OFFSET[0], mouse[1] + TOOLTIP_OFFSET[1])
            self._tooltip.draw(screen, [(name, BODY)], anchor)
