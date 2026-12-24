"""
Classes or Structs:
    DebugWindowProtocol: What the debug playing screen needs from the separate debug window.

Purpose:
    This module lets the debug screen draw its panel without caring where the pixels go.
    The real game uses a second operating system window, while tests use an off-screen surface.
    Making the window injectable keeps the panel testable without a display.

Description:
    DebugWindowProtocol is a typing Protocol with surface, flip, owns and close.
    owns tells whether a pygame event came from this window, so input can be routed.
    DebugWindow and OffscreenDebugWindow in this package satisfy it structurally.
"""

from __future__ import annotations

from typing import Protocol

import pygame


class DebugWindowProtocol(Protocol):
    def surface(self) -> pygame.Surface: ...

    def flip(self) -> None: ...

    def owns(self, event: pygame.event.Event) -> bool: ...

    def close(self) -> None: ...
