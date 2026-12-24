"""
Classes or Structs:
    SettingsScreen: The whole settings window with its two pages.

Purpose:
    This module gives the title and the pause menu one shared settings screen.
    It darkens whatever is behind it, so the menus need no special drawing.
    Everything is saved as soon as the player leaves.

Description:
    SettingsScreen holds the current BaseSettingsPage and follows its PageAction (State pattern).
    Its handle_event method answers False when the player is done.
    Saving goes through the SettingsStore, which writes on a worker thread.
"""

from __future__ import annotations

import pygame

from aog.audio.audio_protocol import AudioProtocol
from aog.audio.interface_sounds import InterfaceSounds
from aog.settings.settings_store import SettingsStore
from aog.ui.settings.base_settings_page import BaseSettingsPage, PageAction
from aog.ui.settings.keys_page import KeysPage
from aog.ui.settings.setting_rows import SettingRows
from aog.ui.settings.settings_page import SettingsPage
from aog.ui.theme import UiTheme
from aog.ui.theme.close_button import CloseButton


class SettingsScreen:
    def __init__(
        self,
        theme: UiTheme,
        sounds: InterfaceSounds,
        audio: AudioProtocol,
        store: SettingsStore,
        in_run: bool,
    ) -> None:
        self._theme = theme
        self._sounds = sounds
        self._store = store
        self.main = SettingsPage(theme, SettingRows(store, sounds, audio).build(in_run))
        self.keys = KeysPage(theme, sounds, store)
        self.page: BaseSettingsPage = self.main

    def handle_event(self, event: pygame.event.Event) -> bool:
        """Returns False when the screen should close."""
        action = self.page.handle_event(CloseButton.as_escape(event, self.page.window))
        if action is PageAction.OPEN_KEYS:
            self._sounds.press()
            self.page = self.keys
        elif action is PageAction.BACK:
            self._sounds.back()
            if self.page is self.main:
                self.main.selected = 0
                self._store.save()
                return False
            self.page = self.main
        return True

    def draw(self, screen: pygame.Surface) -> None:
        self._theme.frames.dim(screen, (6, 5, 12, 200))
        self.page.draw(screen)
