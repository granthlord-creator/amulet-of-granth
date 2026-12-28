"""
Classes or Structs:
    KeysPage: Page where the player puts actions on other keys.

Purpose:
    This module shows every action with its key and lets the player change it.
    A click and a key press are all it takes.
    Taking a used key swaps the two actions, and the page says so.

Description:
    KeysPage is a concrete BaseSettingsPage with the BINDINGS in three columns.
    After an action is chosen, the next key press goes to KeyBindings.rebind.
    The key that chose the action must be released first, so holding Enter binds nothing.
"""

from __future__ import annotations

import pygame

from aog.audio.interface_sounds import InterfaceSounds
from aog.input.constants import MENU_CONFIRM_KEYS
from aog.input.key_binding import BINDINGS
from aog.input.key_chord import KeyChord
from aog.settings.settings_store import SettingsStore
from aog.ui.settings.base_settings_page import BaseSettingsPage, PageAction
from aog.ui.settings.settings_page import DOWN_KEYS, LEFT_KEYS, RIGHT_KEYS, UP_KEYS
from aog.ui.theme import UiTheme
from aog.ui.theme.close_button import CloseButton
from aog.ui.theme.constants import BODY, BRASS_LIGHT, GLASS_LIFT, MUTED, TIME

WINDOW = pygame.Rect(70, 40, 1140, 640)
PER_COLUMN = 14
COLUMN_W = 360
ROW = 32
TOP = 84
HINT = "Click an action, then press its new key, with Shift if you like. Arrows move you too."
WAITING = "Press the new key for {}. Esc cancels."
RESET, DONE = "Back to default keys", "Done"


class KeysPage(BaseSettingsPage):
    def __init__(self, theme: UiTheme, sounds: InterfaceSounds, store: SettingsStore) -> None:
        self._theme = theme
        self.window = WINDOW
        self._sounds = sounds
        self._store = store
        self._keys = store.settings.keys
        self.selected = 0
        self.waiting = False
        self._held: int | None = None
        self.note = HINT
        self.rects = [
            pygame.Rect(
                WINDOW.x + 24 + i // PER_COLUMN * (COLUMN_W + 6),
                WINDOW.y + TOP + i % PER_COLUMN * ROW,
                COLUMN_W,
                ROW - 4,
            )
            for i in range(len(BINDINGS))
        ]
        bottom = WINDOW.bottom - 48
        self.rects += [
            pygame.Rect(WINDOW.centerx - 290, bottom, 270, 32),
            pygame.Rect(WINDOW.centerx + 20, bottom, 270, 32),
        ]

    def handle_event(self, event: pygame.event.Event) -> PageAction:
        if event.type == pygame.KEYUP and event.key == self._held:
            self._held = None
        if self.waiting:
            self._capture(event)
            return PageAction.STAY
        if event.type == pygame.KEYDOWN:
            return self._on_key(event.key)
        if event.type == pygame.MOUSEMOTION:
            self.selected = self._index_at(event.pos, self.selected)
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 3:
            return PageAction.BACK
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            index = self._index_at(event.pos, -1)
            if index >= 0:
                self.selected = index
                return self._confirm()
        return PageAction.STAY

    def _on_key(self, key: int) -> PageAction:
        if key == pygame.K_ESCAPE:
            return PageAction.BACK
        steps = ((UP_KEYS, -1), (DOWN_KEYS, 1), (LEFT_KEYS, -PER_COLUMN), (RIGHT_KEYS, PER_COLUMN))
        for keys, step in steps:
            if key in keys:
                self.selected = max(0, min(len(self.rects) - 1, self.selected + step))
        if key in MENU_CONFIRM_KEYS:
            self._held = key
            return self._confirm()
        return PageAction.STAY

    def _confirm(self) -> PageAction:
        if self.selected == len(BINDINGS) + 1:
            return PageAction.BACK
        self._sounds.press()
        if self.selected == len(BINDINGS):
            self._keys.reset()
            self._store.changed()
            self.note = "All keys are back to their defaults."
        else:
            self.waiting = True
            self.note = WAITING.format(BINDINGS[self.selected].label)
        return PageAction.STAY

    def _capture(self, event: pygame.event.Event) -> None:
        clicked = event.type == pygame.MOUSEBUTTONDOWN
        if clicked or (event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE):
            self.waiting, self.note = False, HINT
            self._sounds.back()
            return
        if event.type != pygame.KEYDOWN or event.key == self._held:
            return
        action = BINDINGS[self.selected]
        chord = KeyChord.of(event.key, getattr(event, "mod", 0))
        if not self._keys.free_for(action.name, chord):
            self.note = "That key can't be used. Press another one, or Esc."
            self._sounds.deny()
            return
        swapped = self._keys.rebind(action.name, chord)
        self._store.changed()
        self._sounds.press()
        self.waiting = False
        self.note = f"{action.label} swapped keys with {swapped.label}." if swapped else HINT

    def _index_at(self, pos: tuple[int, int], fallback: int) -> int:
        return next((i for i, rect in enumerate(self.rects) if rect.collidepoint(pos)), fallback)

    def draw(self, screen: pygame.Surface) -> None:
        text, caps = self._theme.text, self._theme.keys
        self._theme.frames.window(screen, WINDOW)
        CloseButton.draw(screen, WINDOW)
        self._theme.headings.draw(screen, "Keys", WINDOW.centerx, WINDOW.y + 20, 34)
        for i, rect in enumerate(self.rects):
            chosen = i == self.selected
            if chosen:
                screen.fill(GLASS_LIFT, rect)
            color = BRASS_LIGHT if chosen else BODY
            if i >= len(BINDINGS):
                label = RESET if i == len(BINDINGS) else DONE
                text.draw(screen, label, (rect.centerx, rect.y + 9), color, center=True)
                continue
            binding = BINDINGS[i]
            text.draw(screen, binding.label, (rect.x + 14, rect.y + 9), color)
            if chosen and self.waiting:
                text.draw(screen, "press...", (rect.right - 14, rect.y + 9), TIME, right=True)
            else:
                width = caps.width(binding.name)
                caps.draw(screen, binding.name, (rect.right - 14 - width, rect.y + 2))
        color = TIME if self.waiting else MUTED
        text.draw(screen, self.note, (WINDOW.centerx, WINDOW.bottom - 88), color, center=True)
