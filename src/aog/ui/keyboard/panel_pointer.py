"""
Classes or Structs:
    PanelPointer: The place on a window that the keyboard points at.

Purpose:
    This module lets the keyboard use everything that was made for the mouse.
    A window asks it where the pointer is and gets the keyboard's place or the mouse's.
    Tooltips and highlights then work for both without any extra code.

Description:
    PanelPointer holds one screen position, or None while the mouse is in charge.
    The window's input handler moves it to the middle of an entry.
    Moving the mouse releases it.
"""

from __future__ import annotations

import pygame


class PanelPointer:
    def __init__(self) -> None:
        self.pos: tuple[int, int] | None = None

    def point(self, rect: pygame.Rect) -> None:
        self.pos = rect.center

    def release(self) -> None:
        self.pos = None

    def at(self, mouse: tuple[int, int]) -> tuple[int, int]:
        return mouse if self.pos is None else self.pos
