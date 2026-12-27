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

    def handle_event(self, event: pygame.event.Event) -> PlayOutcome | None:
        c = self._controller
        if event.type == pygame.KEYDOWN and (
            self._keys.triggers("spellbook", event.key) or event.key == pygame.K_ESCAPE
        ):
            c.spellbook_open = False
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 3:
            c.spellbook_open = False
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            key = self._view.spell_at(event.pos)
            if key is None:
                return None
            if c.act(MemorizeSpellCommand(key)):
                self._sounds.press()
            else:
                c.flash("Hotbar is full", GREY)
        return None
