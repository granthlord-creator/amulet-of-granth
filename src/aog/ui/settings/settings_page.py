"""
Classes or Structs:
    SettingsPage: List of settings that can be changed with the mouse or the keyboard.

Purpose:
    This module shows sound, picture and pickup settings in one window.
    Mouse and keyboard work equally well on every row.
    Each row shows its current value, so no change is ever hidden.

Description:
    SettingsPage is a concrete BaseSettingsPage that draws a list of SettingRow objects.
    The left and right arrows change a value, and a click on a volume bar sets it directly.
    The row rectangles are fixed when the page is built, so clicks never depend on drawing.
"""

from __future__ import annotations

import pygame

from aog.input.constants import MENU_CONFIRM_KEYS
from aog.rendering.constants import SCREEN_HEIGHT, SCREEN_WIDTH
from aog.ui.settings.base_settings_page import BaseSettingsPage, PageAction
from aog.ui.settings.setting_row import SettingRow
from aog.ui.theme import UiTheme
from aog.ui.theme.close_button import CloseButton
from aog.ui.theme.constants import (
    BODY,
    BRASS_DARK,
    BRASS_LIGHT,
    GLASS_LIFT,
    MUTED,
    SAND,
    SAND_DEEP,
)

WIDTH = 620
ROW = 26
TEXT_DROP = 6
HEADER = 34
TOP = 74
BUTTON_GAP = 12
VALUE_X = 300
VALUE_W = 270
BAR_W = 160
UP_KEYS = (pygame.K_UP, pygame.K_w)
DOWN_KEYS = (pygame.K_DOWN, pygame.K_s)
LEFT_KEYS = (pygame.K_LEFT, pygame.K_a)
RIGHT_KEYS = (pygame.K_RIGHT, pygame.K_d)


class SettingsPage(BaseSettingsPage):
    def __init__(self, theme: UiTheme, rows: tuple[SettingRow, ...]) -> None:
        self._theme = theme
        self.rows = rows
        self.selected = 0
        self.window, self.rects = self._layout(rows)
        self._dragging = False

    @staticmethod
    def _layout(rows: tuple[SettingRow, ...]) -> tuple[pygame.Rect, list[pygame.Rect]]:
        rects, y, before_buttons = [], TOP, True
        for row in rows:
            y += HEADER if row.header else 0
            if row.is_button and before_buttons:
                y, before_buttons = y + BUTTON_GAP, False
            rects.append(pygame.Rect(24, y, WIDTH - 48, ROW))
            y += ROW
        window = pygame.Rect(0, 0, WIDTH, y + 22)
        window.center = (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)
        return window, [rect.move(window.topleft) for rect in rects]

    def bar(self, index: int) -> pygame.Rect:
        """The volume bar of a row."""
        rect = self.rects[index]
        return pygame.Rect(self.window.x + VALUE_X + 24, rect.y + 7, BAR_W, 14)

    def handle_event(self, event: pygame.event.Event) -> PageAction:
        if event.type == pygame.KEYDOWN:
            return self._on_key(event.key)
        if event.type == pygame.MOUSEBUTTONUP:
            self._dragging = False
        elif event.type == pygame.MOUSEMOTION:
            if self._dragging:
                self._pick(event.pos[0])
            else:
                self.selected = self._row_at(event.pos, self.selected)
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 3:
            return PageAction.BACK
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            return self._on_click(event.pos)
        return PageAction.STAY

    def _on_key(self, key: int) -> PageAction:
        row = self.rows[self.selected]
        if key == pygame.K_ESCAPE:
            return PageAction.BACK
        if key in UP_KEYS or key in DOWN_KEYS:
            step = -1 if key in UP_KEYS else 1
            self.selected = (self.selected + step) % len(self.rows)
        elif key in MENU_CONFIRM_KEYS:
            row.change(1)
            return row.action
        elif not row.is_button and (key in LEFT_KEYS or key in RIGHT_KEYS):
            row.change(-1 if key in LEFT_KEYS else 1)
        return PageAction.STAY

    def _on_click(self, pos: tuple[int, int]) -> PageAction:
        index = self._row_at(pos, -1)
        if index < 0:
            return PageAction.STAY
        self.selected, row = index, self.rows[index]
        if row.pick is not None and self.bar(index).inflate(8, 14).collidepoint(pos):
            self._dragging = True
            self._pick(pos[0])
            return PageAction.STAY
        middle = self.window.x + VALUE_X + VALUE_W // 2
        row.change(-1 if row.pick is not None and pos[0] < middle else 1)
        return row.action

    def _pick(self, x: int) -> None:
        bar, row = self.bar(self.selected), self.rows[self.selected]
        if row.pick is not None:
            row.pick(max(0.0, min(1.0, (x - bar.x) / bar.w)))

    def _row_at(self, pos: tuple[int, int], fallback: int) -> int:
        return next((i for i, rect in enumerate(self.rects) if rect.collidepoint(pos)), fallback)

    def draw(self, screen: pygame.Surface) -> None:
        window, text = self.window, self._theme.text
        self._theme.frames.window(screen, window)
        CloseButton.draw(screen, window)
        self._theme.headings.draw(screen, "Settings", window.centerx, window.y + 20, 34)
        for i, (row, rect) in enumerate(zip(self.rows, self.rects, strict=True)):
            if row.header:
                text.draw(screen, row.header, (rect.x + 4, rect.y - 21), BRASS_LIGHT)
                screen.fill(BRASS_DARK, (rect.x, rect.y - 3, rect.w, 2))
            chosen = i == self.selected
            if chosen:
                screen.fill(GLASS_LIFT, rect)
            color = BRASS_LIGHT if chosen else BODY
            if row.is_button:
                text.draw(screen, row.label, (rect.centerx, rect.y + TEXT_DROP), color, center=True)
            else:
                text.draw(screen, row.label, (rect.x + 16, rect.y + TEXT_DROP), color)
                self._draw_value(screen, i, chosen)

    def _draw_value(self, screen: pygame.Surface, index: int, chosen: bool) -> None:
        row, rect, text = self.rows[index], self.rects[index], self._theme.text
        assert row.value is not None
        left, arrows = self.window.x + VALUE_X, BRASS_LIGHT if chosen else MUTED
        text.draw(screen, "<", (left, rect.y + TEXT_DROP), arrows)
        text.draw(screen, ">", (left + VALUE_W, rect.y + TEXT_DROP), arrows, right=True)
        if row.fraction is None:
            middle = (left + VALUE_W // 2, rect.y + TEXT_DROP)
            text.draw(screen, row.value(), middle, BODY, center=True)
            return
        self._theme.frames.bar(screen, self.bar(index), row.fraction(), SAND, SAND_DEEP)
        text.draw(screen, row.value(), (left + VALUE_W - 22, rect.y + TEXT_DROP), BODY, right=True)
