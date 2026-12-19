"""
Classes or Structs:
    OffscreenDebugWindow: Stand-in debug window that draws to a plain surface.

Purpose:
    This module lets tests and headless runs use the debug screen without a second window.
    Some video drivers cannot open extra windows, and tests should never depend on one.
    Events addressed to this object are routed exactly like events from the real window.

Description:
    OffscreenDebugWindow satisfies DebugWindowProtocol with an in-memory pygame Surface.
    owns accepts events whose window attribute is this object, which tests set explicitly.
    flip only counts frames, so tests can check that the panel was presented.
"""

from __future__ import annotations

import pygame

from aog.ui.debug.debug_window import WINDOW_SIZE


class OffscreenDebugWindow:
    def __init__(self, size: tuple[int, int] = WINDOW_SIZE) -> None:
        self._surface = pygame.Surface(size)
        self.flips = 0
        self.closed = False

    def surface(self) -> pygame.Surface:
        return self._surface

    def flip(self) -> None:
        self.flips += 1

    def owns(self, event: pygame.event.Event) -> bool:
        return getattr(event, "window", None) is self

    def close(self) -> None:
        self.closed = True
