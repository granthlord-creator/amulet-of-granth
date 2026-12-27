"""
Classes or Structs:
    ScreenSounds: Plays a click when a panel of the playing screen opens or closes.

Purpose:
    This module gives the bag, spellbook, help and pause screens open and close sounds.
    One rule covers keys, hotbar clicks and right clicks, so no way of opening is silent.
    It stays quiet when a button already answered the same key press or click.

Description:
    ScreenSounds is an Observer that compares the input mode before and after each event.
    Leaving an aiming mode only counts as going back when the player cancelled it.
    It runs on the main thread inside PlayingState.handle_event.
"""

from __future__ import annotations

import pygame

from aog.audio.interface_sounds import InterfaceSounds
from aog.states.playing.modes.base_play_mode import BasePlayMode


class ScreenSounds:
    def __init__(
        self,
        sounds: InterfaceSounds,
        panels: tuple[BasePlayMode, ...],
        aiming: tuple[BasePlayMode, ...],
    ) -> None:
        self._sounds = sounds
        self._panels = panels
        self._aiming = aiming

    def react(
        self, event: pygame.event.Event, before: BasePlayMode, after: BasePlayMode, count: int
    ) -> None:
        """Count is how many interface sounds had been played before the event."""
        if before is after or self._sounds.count != count:
            return
        if after in self._panels or after in self._aiming:
            self._sounds.press()
        elif before in self._panels or (before in self._aiming and self._cancels(event)):
            self._sounds.back()

    @staticmethod
    def _cancels(event: pygame.event.Event) -> bool:
        if event.type == pygame.KEYDOWN:
            return event.key == pygame.K_ESCAPE
        return event.type == pygame.MOUSEBUTTONDOWN and event.button == 3
