"""
Classes or Structs:
    SpellbookMode: Input mode while the spellbook screen is open.

Purpose:
    This module sends input to the spellbook screen while it is open.
    Clicking a spell memorizes or forgets it, which changes the hotbar.
    The M key, Escape or a right click closes the book again.

Description:
    SpellbookMode is a concrete State of the playing screen's State pattern.
    Clicks become free MemorizeSpellCommand actions sent through the PlayerController.
    It hit-tests against the SpellbookView rows that were last drawn, on the main thread.
"""

from __future__ import annotations

import pygame

from aog.audio.interface_sounds import InterfaceSounds
from aog.commands.memorize_spell_command import MemorizeSpellCommand
from aog.input.constants import ARROW_STEPS, MENU_CONFIRM_KEYS
from aog.input.key_bindings import KeyBindings
from aog.rendering.constants import GREY
from aog.states.playing.modes.base_play_mode import BasePlayMode
from aog.states.playing.play_outcome import PlayOutcome
from aog.states.playing.player_controller import PlayerController
from aog.ui.spellbook.spellbook_layout import PANEL
from aog.ui.spellbook.spellbook_view import SpellbookView


class SpellbookMode(BasePlayMode):
    window = PANEL

    def __init__(
        self,
        controller: PlayerController,
        view: SpellbookView,
        sounds: InterfaceSounds,
        keys: KeyBindings,
    ) -> None:
        self._keys = keys
        self._controller = controller
        self._view = view
        self._sounds = sounds
        self._held: int | None = None

    def handle_event(self, event: pygame.event.Event) -> PlayOutcome | None:
        c = self._controller
        if event.type == pygame.KEYDOWN and (
            self._keys.triggers("spellbook", event.key) or event.key == pygame.K_ESCAPE
        ):
            self._close()
        elif event.type == pygame.KEYDOWN and event.key != self._held:
            self._on_key(event)
        elif event.type == pygame.KEYUP and event.key == self._held:
            self._held = None
        elif event.type == pygame.MOUSEMOTION:
            self._view.pointer.release()
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 3:
            self._close()
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            self._memorize(self._view.spell_at(event.pos))
        return None

    def _close(self) -> None:
        self._held = None
        self._view.pointer.release()
        self._controller.spellbook_open = False

    def _on_key(self, event: pygame.event.Event) -> None:
        view = self._view
        if event.key in ARROW_STEPS:
            view.walk(ARROW_STEPS[event.key])
            return
        chosen = view.spell_at(view.pointer.pos) if view.pointer.pos else None
        if event.key not in MENU_CONFIRM_KEYS:
            chosen = view.spell_of(self._keys, event)
        if chosen is not None:
            self._held = event.key
            self._memorize(chosen)

    def _memorize(self, key: str | None) -> None:
        """Put a spell on the hotbar or take it off."""
        if key is None:
            return
        if self._controller.act(MemorizeSpellCommand(key)):
            self._sounds.press()
        else:
            self._controller.flash("Hotbar is full", GREY)
