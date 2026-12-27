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

from aog.input.key_bindings import KeyBindings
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
            if self._keys.triggers("map", event.key) or event.key == pygame.K_ESCAPE:
                c.map_open = False
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 3:
            c.map_open = False
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            c.map_open = False
            tile = LargeMapOverlay.layout(c.world).tile_at(event.pos)
            if tile is not None:
                c.travel_to(tile)
        return None
