"""
Classes or Structs:
    PerkPickMode: Play mode that waits for the player to choose an offered perk.

Purpose:
    This module pauses normal play while a perk offer is waiting.
    Number keys, arrow keys with Enter, and mouse clicks all choose a card.
    Escape opens the pause menu, so the player is never trapped on the screen.

Description:
    PerkPickMode implements the BasePlayMode State used by PlayingState while offers are pending.
    A choice becomes a ChoosePerkCommand sent through the PlayerController like any action.
    It shares the PerkPickOverlay with the view so clicks hit exactly the cards that were drawn.
"""

from __future__ import annotations

import pygame

from aog.commands.choose_perk_command import ChoosePerkCommand
from aog.input.constants import CONFIRM_KEYS, PERK_KEYS
from aog.states.playing.modes.base_play_mode import BasePlayMode
from aog.states.playing.play_outcome import PlayOutcome
from aog.states.playing.player_controller import PlayerController
from aog.ui.perk_pick_overlay import PerkPickOverlay


class PerkPickMode(BasePlayMode):
    def __init__(self, controller: PlayerController, overlay: PerkPickOverlay) -> None:
        self._controller = controller
        self._overlay = overlay

    def handle_event(self, event: pygame.event.Event) -> PlayOutcome | None:
        offers = self._controller.world.perk_offers
        if not offers:
            return None
        count = len(offers[0])
        overlay = self._overlay
        if event.type == pygame.MOUSEMOTION:
            hovered = overlay.card_at(event.pos)
            if hovered is not None:
                overlay.selected = hovered
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            clicked = overlay.card_at(event.pos)
            if clicked is not None:
                self._choose(clicked)
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self._controller.release_keys()
                self._controller.paused = True
                return None
            if event.key in PERK_KEYS:
                self._choose(PERK_KEYS[event.key])
            elif event.key in (pygame.K_LEFT, pygame.K_a):
                overlay.selected = (overlay.selected - 1) % count
            elif event.key in (pygame.K_RIGHT, pygame.K_d):
                overlay.selected = (overlay.selected + 1) % count
            elif event.key in CONFIRM_KEYS:
                self._choose(overlay.selected)
        return None

    def _choose(self, index: int) -> None:
        offer = self._controller.world.perk_offers[0]
        if 0 <= index < len(offer):
            self._controller.act(ChoosePerkCommand(offer[index]))
            self._overlay.selected = 0
