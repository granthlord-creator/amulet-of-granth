"""
Classes or Structs:
    CardPickMode: Play mode that waits for the player to pick one card of an overlay.

Purpose:
    This module pauses normal play while a level-up or a perk is waiting to be chosen.
    Number keys, arrow keys with Enter, and mouse clicks all choose a card.
    Escape opens the pause menu, so the player is never trapped on the screen.

Description:
    CardPickMode implements the BasePlayMode State for any BaseCardOverlay.
    The injected Strategy function turns a card number into a command, or None if it is too high.
    It shares the overlay with the view, so clicks hit exactly the cards that were drawn.
"""

from __future__ import annotations

from collections.abc import Callable

import pygame

from aog.audio.interface_sounds import InterfaceSounds
from aog.commands.base_command import BaseCommand
from aog.ecs.world import World
from aog.input.constants import CONFIRM_KEYS, PERK_KEYS
from aog.states.playing.modes.base_play_mode import BasePlayMode
from aog.states.playing.play_outcome import PlayOutcome
from aog.states.playing.player_controller import PlayerController
from aog.ui.base_card_overlay import BaseCardOverlay

CommandForCard = Callable[[World, int], BaseCommand | None]


class CardPickMode(BasePlayMode):
    def __init__(
        self,
        controller: PlayerController,
        overlay: BaseCardOverlay,
        command: CommandForCard,
        sounds: InterfaceSounds,
    ) -> None:
        self._controller = controller
        self._overlay = overlay
        self._command = command
        self._sounds = sounds

    def handle_event(self, event: pygame.event.Event) -> PlayOutcome | None:
        before, count = self._overlay.selected, self._sounds.count
        self._on_event(event)
        if self._overlay.selected != before and self._sounds.count == count:
            self._sounds.move()
        return None

    def _on_event(self, event: pygame.event.Event) -> None:
        overlay = self._overlay
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            self._controller.release_keys()
            self._controller.paused = True
        elif event.type == pygame.MOUSEMOTION:
            hovered = overlay.card_at(event.pos)
            if hovered is not None:
                overlay.selected = hovered
        elif overlay.ready and overlay.cards:
            self._pick(event)

    def _pick(self, event: pygame.event.Event) -> None:
        overlay = self._overlay
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            clicked = overlay.card_at(event.pos)
            if clicked is not None:
                self._choose(clicked)
        elif event.type == pygame.KEYDOWN:
            if event.key in PERK_KEYS:
                self._choose(PERK_KEYS[event.key])
            elif event.key in (pygame.K_LEFT, pygame.K_a):
                overlay.selected = (overlay.selected - 1) % len(overlay.cards)
            elif event.key in (pygame.K_RIGHT, pygame.K_d):
                overlay.selected = (overlay.selected + 1) % len(overlay.cards)
            elif event.key in CONFIRM_KEYS:
                self._choose(overlay.selected)

    def _choose(self, index: int) -> None:
        command = self._command(self._controller.world, index)
        if command is not None and self._controller.act(command):
            self._sounds.press()
            self._overlay.new_choice()
