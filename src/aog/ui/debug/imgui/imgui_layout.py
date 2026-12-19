"""
Classes or Structs:
    ImguiLayout: Cursor that hands out widget rectangles in rows and columns.

Purpose:
    This module places widgets one under another without manual coordinates.
    A row splits the width into equal columns so buttons can sit side by side.
    Indenting lets collapsible sections nest visually.

Description:
    ImguiLayout is a simple Builder-style cursor reset at the start of every frame.
    next_rect returns the next rectangle and moves down, or across while a row is open.
    The lowest point reached is kept so the context can scroll the whole panel.
"""

from __future__ import annotations

import pygame


class ImguiLayout:
    def __init__(self) -> None:
        self.x = self.y = self.width = self.spacing = 0
        self.bottom = 0
        self._row: list[int] | None = None
        self._row_x = 0
        self._row_height = 0
        self._indents: list[int] = []

    def reset(self, x: int, y: int, width: int, spacing: int) -> None:
        self.x, self.y, self.width, self.spacing = x, y, width, spacing
        self.bottom = y
        self._row = None
        self._indents.clear()

    def begin_row(self, columns: int) -> None:
        columns = max(1, columns)
        gap = self.spacing * (columns - 1)
        cell = (self.width - gap) // columns
        self._row = [cell] * columns
        self._row_x, self._row_height = self.x, 0

    def end_row(self) -> None:
        if self._row is None:
            return
        self._row = None
        if self._row_height:
            self.y += self._row_height + self.spacing
            self.bottom = max(self.bottom, self.y)

    def next_rect(self, height: int, width: int | None = None) -> pygame.Rect:
        if self._row is not None:
            cell = self._row.pop(0) if self._row else self.width
            rect = pygame.Rect(self._row_x, self.y, width or cell, height)
            self._row_x += cell + self.spacing
            self._row_height = max(self._row_height, height)
            if not self._row:
                self.end_row()
            return rect
        rect = pygame.Rect(self.x, self.y, width or self.width, height)
        self.y += height + self.spacing
        self.bottom = max(self.bottom, self.y)
        return rect

    def indent(self, amount: int) -> None:
        self._indents.append(amount)
        self.x += amount
        self.width -= amount

    def unindent(self) -> None:
        if self._indents:
            amount = self._indents.pop()
            self.x -= amount
            self.width += amount
