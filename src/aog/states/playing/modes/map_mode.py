"""
Classes or Structs:
    MapMode: Input mode while the large map is open.

Purpose:
    This module sends input to the large map while it covers the screen.
    A click on the map closes it and starts walking to that spot.
    The V key, Escape, a right click or a click beside the map closes it without moving.

Description:
    MapMode is a concrete State of the playing screen's State pattern.
    It reads clicks through the LargeMapOverlay's MapLayout and hands tiles to the PlayerController.
    The game stands still while it is open, and everything runs on the main thread.
"""

from __future__ import annotations

import pygame

from aog.input.constants import MENU_CONFIRM_KEYS
from aog.input.input_action import InputAction
from aog.input.key_bindings import KeyBindings
from aog.states.playing.cursor_keys import STRIDE
from aog.states.playing.modes.base_play_mode import BasePlayMode
from aog.states.playing.play_outcome import PlayOutcome
from aog.states.playing.player_controller import PlayerController
from aog.ui.constants import LARGE_MAP_PLATE
from aog.ui.large_map_overlay import LargeMapOverlay


class MapMode(BasePlayMode):
    window = LARGE_MAP_PLATE

    def __init__(self, controller: PlayerController, keys: KeyBindings) -> None:
        self._controller = controller
        self._keys = keys

    def handle_event(self, event: pygame.event.Event) -> PlayOutcome | None:
        c = self._controller
        if event.type == pygame.KEYDOWN:
            self._on_key(event)
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 3:
            c.map_open = False
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            c.map_open = False
            tile = LargeMapOverlay.layout(c.world).tile_at(event.pos)
            if tile is not None:
                c.travel_to(tile)
        elif event.type == pygame.MOUSEMOTION:
            c.map_spot = None
        return None

    def _on_key(self, event: pygame.event.Event) -> None:
        c, binding = self._controller, self._keys.lookup(event.key)
        shifted = bool(getattr(event, "mod", 0) & pygame.KMOD_SHIFT)
        if self._keys.triggers("map", event.key) or event.key == pygame.K_ESCAPE:
            c.map_open = False
        elif event.key in MENU_CONFIRM_KEYS and c.map_spot is not None:
            c.map_open = False
            c.travel_to(c.map_spot)
        elif event.key == pygame.K_TAB:
            self._jump(back=shifted)
        elif binding is not None and binding.action is InputAction.MOVE:
            (x, y), (dx, dy) = c.map_spot or c.world.player.position.point, binding.direction
            stride = STRIDE if shifted else 1
            width, height = c.world.visible.shape
            spot = x + dx * stride, y + dy * stride
            c.map_spot = max(0, min(width - 1, spot[0])), max(0, min(height - 1, spot[1]))

    def _jump(self, back: bool) -> None:
        """From one enemy, item or staircase to the next."""
        c = self._controller
        spots = c.look_spots()
        if spots:
            step = -1 if back else 1
            now = spots.index(c.map_spot) if c.map_spot in spots else (0 if back else -1)
            c.map_spot = spots[(now + step) % len(spots)]
