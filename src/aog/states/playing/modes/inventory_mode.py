"""
Classes or Structs:
    InventoryMode: Input mode while the character and bag screen is open.

Purpose:
    This module sends all input to the inventory screen while it is open.
    The game world ignores keys and clicks meanwhile.
    The bag closes when the inventory controller says so.

Description:
    InventoryMode is a concrete State wrapping the InventoryController.
    It passes the current time in milliseconds for double-click detection.
    It runs on the main thread like all input handling.
"""

from __future__ import annotations

import pygame

from aog.states.playing.modes.base_play_mode import BasePlayMode
from aog.states.playing.play_outcome import PlayOutcome
from aog.states.playing.player_controller import PlayerController
from aog.ui.inventory.constants import PANEL
from aog.ui.inventory.inventory_controller import InventoryController


class InventoryMode(BasePlayMode):
    window = PANEL

    def __init__(self, controller: PlayerController, inventory: InventoryController) -> None:
        self._controller = controller
        self._inventory = inventory

    def handle_event(self, event: pygame.event.Event) -> PlayOutcome | None:
        if not self._inventory.handle_event(event, pygame.time.get_ticks()):
            self._controller.inventory_open = False
        return None
