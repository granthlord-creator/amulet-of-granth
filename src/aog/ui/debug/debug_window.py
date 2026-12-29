"""
Classes or Structs:
    DebugWindow: A second operating system window that shows the debug panel.

Purpose:
    This module opens the separate window where the debug arena tools live.
    Keeping the tools out of the game window leaves the arena view uncluttered.
    Closing it never quits the game, and leaving the arena closes it.

Description:
    DebugWindow wraps pygame-ce's Window class and draws through its software surface.
    Events carry a window attribute, which owns compares to route input to the panel.
    Every call happens on the main thread, which owns all windows and input.
"""

from __future__ import annotations

import sys

import pygame

WINDOW_TITLE = "Granth Debug Arena"
WINDOW_SIZE = (460, 860)


class DebugWindow:
    def __init__(self, title: str = WINDOW_TITLE, size: tuple[int, int] = WINDOW_SIZE) -> None:
        self._window: pygame.Window | None = pygame.Window(title, size, resizable=True)

    @classmethod
    def open(cls) -> DebugWindow:
        if sys.platform == "emscripten":
            raise pygame.error("a web page has room for one window only")
        return cls()

    def surface(self) -> pygame.Surface:
        assert self._window is not None
        return self._window.get_surface()

    def flip(self) -> None:
        if self._window is not None:
            self._window.flip()

    def owns(self, event: pygame.event.Event) -> bool:
        window = getattr(event, "window", None)
        return window is not None and self._window is not None and window.id == self._window.id

    def close(self) -> None:
        if self._window is not None:
            self._window.destroy()
            self._window = None
