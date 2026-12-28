"""
Classes or Structs:
    MapCursor: The tile the player points at with the keyboard.

Purpose:
    This module gives the keyboard everything the mouse can do on the map.
    Looking, aiming and blinking all use the same cursor and the same keys.
    The cursor stays hidden until a key moves it, so mouse players never see it.

Description:
    MapCursor holds one tile, or None while the mouse is in charge.
    It keeps the tile inside the map and inside the part of it that the screen shows.
    The cycle method jumps along a list of interesting spots, nearest first.
"""

from __future__ import annotations

from collections.abc import Sequence

from aog.core.types import Point
from aog.states.playing.game_session import GameSession

SIDE, ABOVE, BELOW = 19, 9, 12


class MapCursor:
    def __init__(self, session: GameSession) -> None:
        self._session = session
        self.tile: Point | None = None

    def hide(self) -> None:
        self.tile = None

    def put(self, tile: Point) -> None:
        world = self._session.world
        x, y = world.player.position.point
        width, height = world.visible.shape
        left, top = max(0, x - SIDE), max(0, y - ABOVE)
        right, low = min(width - 1, x + SIDE), min(height - 1, y + BELOW)
        self.tile = max(left, min(right, tile[0])), max(top, min(low, tile[1]))

    def move(self, step: Point, tiles: int = 1) -> None:
        x, y = self.tile or self._session.world.player.position.point
        self.put((x + step[0] * tiles, y + step[1] * tiles))

    def cycle(self, spots: Sequence[Point], back: bool = False) -> None:
        """Jump to the next spot, or to the first one when the cursor is on none of them."""
        if not spots:
            return
        if self.tile in spots:
            index = spots.index(self.tile) + (-1 if back else 1)
        else:
            index = -1 if back else 0
        self.put(spots[index % len(spots)])
