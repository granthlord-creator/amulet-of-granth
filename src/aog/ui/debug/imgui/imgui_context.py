"""
Classes or Structs:
    ImguiContext: Per-frame state of the immediate-mode debug interface.

Purpose:
    This module is the only place where the immediate-mode interface remembers anything.
    Widgets are plain functions that draw and answer in the same call, so state must live here.
    It tracks the mouse, the keyboard, which widget is hot, active or focused, and scroll offsets.

Description:
    ImguiContext follows the classic IMGUI design: begin_frame, widget calls, then end_frame.
    The interact method implements hot and active tracking for any rectangle with a string id.
    The retained dictionary keeps scroll positions, open sections, text buffers and selections.
"""

from __future__ import annotations

from typing import Any

import pygame

from aog.core.types import Color
from aog.ui.debug.imgui.imgui_input import ImguiInput
from aog.ui.debug.imgui.imgui_layout import ImguiLayout
from aog.ui.debug.imgui.imgui_style import ImguiStyle

ROOT_SCROLL = "__root_scroll__"
ROOT_SCROLL_PIXELS = 30


class ImguiContext:
    def __init__(self, font: pygame.font.Font, style: ImguiStyle | None = None) -> None:
        self.font = font
        self.style = style or ImguiStyle()
        self.input = ImguiInput()
        self.layout = ImguiLayout()
        self.retained: dict[str, Any] = {}
        self.surface = pygame.Surface((1, 1))
        self.hot: str | None = None
        self.active: str | None = None
        self.focused: str | None = None
        self.wheel_used = False
        self._clicked_any = False

    def feed(self, event: pygame.event.Event) -> None:
        self.input.feed(event)

    def begin_frame(self, surface: pygame.Surface) -> None:
        self.surface = surface
        self.hot = None
        self.wheel_used = False
        self._clicked_any = False
        surface.fill(self.style.background)
        pad = self.style.padding
        scroll = int(self.retained.get(ROOT_SCROLL, 0))
        self.layout.reset(pad, pad - scroll, surface.get_width() - 2 * pad, self.style.spacing)

    def end_frame(self) -> None:
        if self.input.pressed and not self._clicked_any:
            self.focused = None
        if not self.input.down:
            self.active = None
        if self.input.wheel and not self.wheel_used:
            content = self.layout.bottom + int(self.retained.get(ROOT_SCROLL, 0))
            limit = max(0, content - self.surface.get_height())
            scroll = int(self.retained.get(ROOT_SCROLL, 0)) - self.input.wheel * ROOT_SCROLL_PIXELS
            self.retained[ROOT_SCROLL] = min(max(0, scroll), limit)
        self.input.next_frame()

    def interact(self, widget_id: str, rect: pygame.Rect) -> tuple[bool, bool]:
        """Hot and active tracking: returns (hovered, clicked this frame)."""
        clip = self.surface.get_clip()
        hovered = rect.collidepoint(self.input.mouse) and clip.collidepoint(self.input.mouse)
        if hovered:
            self.hot = widget_id
        clicked = hovered and self.input.pressed
        if clicked:
            self.active = widget_id
            self._clicked_any = True
        return hovered, clicked

    def frame_color(self, widget_id: str, hovered: bool) -> Color:
        if self.active == widget_id:
            return self.style.frame_active
        return self.style.frame_hot if hovered else self.style.frame

    def text(self, text: str, pos: tuple[int, int], color: Color | None = None) -> pygame.Rect:
        image = self.font.render(text, True, color or self.style.text)
        return self.surface.blit(image, pos)

    def text_in(self, text: str, rect: pygame.Rect, color: Color | None = None) -> None:
        """Draw text vertically centred inside rect, clipped to it."""
        image = self.font.render(text, True, color or self.style.text)
        old = self.surface.get_clip()
        self.surface.set_clip(rect.clip(old))
        self.surface.blit(image, (rect.x + 4, rect.centery - image.get_height() // 2))
        self.surface.set_clip(old)

    def get(self, key: str, default: Any) -> Any:
        """Retained value for key, created from default on first use."""
        if key not in self.retained:
            self.retained[key] = default
        return self.retained[key]

    def put(self, key: str, value: Any) -> None:
        self.retained[key] = value
