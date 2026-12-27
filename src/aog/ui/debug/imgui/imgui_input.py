"""
Classes or Structs:
    ImguiInput: Mouse and keyboard state collected for one immediate-mode frame.

Purpose:
    This module turns pygame events into the simple input the widgets read.
    Widgets ask whether the mouse was pressed or a key was typed this frame, not about events.
    Tests feed synthetic events through the same path as the real debug window.

Description:
    ImguiInput is a mutable slotted dataclass filled by feed and cleared by next_frame.
    Mouse position and button state persist between frames, while presses, wheel and text do not.
    It runs on the main thread together with the window that produced the events.
"""

from __future__ import annotations

from dataclasses import dataclass, field

import pygame

WHEEL_UP = 4
WHEEL_DOWN = 5


@dataclass(slots=True)
class ImguiInput:
    mouse: tuple[int, int] = (-1, -1)
    down: bool = False
    pressed: bool = False
    released: bool = False
    wheel: int = 0
    text: str = ""
    keys: list[int] = field(default_factory=list)

    def feed(self, event: pygame.event.Event) -> None:
        if event.type == pygame.MOUSEMOTION:
            self.mouse = tuple(event.pos)
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            self.mouse, self.down, self.pressed = tuple(event.pos), True, True
        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            self.mouse, self.down, self.released = tuple(event.pos), False, True
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button in (WHEEL_UP, WHEEL_DOWN):
            self.wheel += 1 if event.button == WHEEL_UP else -1
        elif event.type == pygame.MOUSEWHEEL:
            self.wheel += int(event.y)
        elif event.type == pygame.TEXTINPUT:
            self.text += event.text
        elif event.type == pygame.KEYDOWN:
            self.keys.append(event.key)
        elif event.type == pygame.WINDOWLEAVE:
            self.mouse = (-1, -1)

    def next_frame(self) -> None:
        self.pressed = self.released = False
        self.wheel = 0
        self.text = ""
        self.keys.clear()
