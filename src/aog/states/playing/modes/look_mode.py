"""
Classes or Structs:
    LookMode: Input mode for reading about things on the map with the keyboard.

Purpose:
    This module lets the player study enemies and items without the mouse.
    Looking around takes no time, as in every classic roguelike.
    Enter walks to the chosen tile, so it is also a quick way to travel.

Description:
    LookMode is a concrete State that moves the shared MapCursor through CursorKeys.
    The HoverInspector shows the same description as for the mouse.
    Escape, the look key or any click ends it.
"""

from __future__ import annotations

import pygame

from aog.input.constants import MENU_CONFIRM_KEYS
from aog.input.key_bindings import KeyBindings
from aog.states.playing.cursor_keys import CursorKeys
from aog.states.playing.modes.base_play_mode import BasePlayMode
from aog.states.playing.play_outcome import PlayOutcome
from aog.states.playing.player_controller import PlayerController


class LookMode(BasePlayMode):
    def __init__(self, controller: PlayerController, keys: KeyBindings) -> None:
        self._controller = controller
        self._keys = keys
        self._cursor = CursorKeys(controller.aim.cursor, keys, controller.look_spots)

    def handle_event(self, event: pygame.event.Event) -> PlayOutcome | None:
        c = self._controller
        if event.type == pygame.MOUSEBUTTONDOWN:
            c.stop_looking()
        elif self._cursor.handle(event) or event.type != pygame.KEYDOWN:
            return None
        elif event.key == pygame.K_ESCAPE or self._keys.triggers("look", event.key):
            c.stop_looking()
        elif event.key in MENU_CONFIRM_KEYS:
            tile = c.aim.cursor.tile
            c.stop_looking()
            if tile is not None:
                c.walk_to(tile)
        return None
