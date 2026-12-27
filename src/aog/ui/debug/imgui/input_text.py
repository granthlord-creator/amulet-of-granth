"""
Classes or Structs:
    None

Purpose:
    This module draws a one-line text field in the immediate-mode panel.
    Filters for long lists and typed tile coordinates are entered with it.
    A numeric field accepts only digits and a leading minus sign.

Description:
    The input_text function keeps its text buffer in the context's retained map under its id.
    Clicking the field focuses it, typed text is appended and Backspace removes a character.
    Enter, Escape or a click elsewhere ends the focus, and the current text is returned every frame.
"""

from __future__ import annotations

import pygame

from aog.ui.debug.imgui.imgui_context import ImguiContext

LABEL_SHARE = 0.4


def input_text(
    ctx: ImguiContext, widget_id: str, text: str, numeric: bool = False, initial: str = ""
) -> str:
    style = ctx.style
    key = f"text:{widget_id}"
    buffer = str(ctx.get(key, initial))
    rect = ctx.layout.next_rect(style.row_height)
    label_width = int(rect.width * LABEL_SHARE) if text else 0
    field = pygame.Rect(rect.x + label_width, rect.y, rect.width - label_width, rect.height)
    hovered, clicked = ctx.interact(key, field)
    if clicked:
        ctx.focused = key
    if ctx.focused == key:
        buffer = _edit(ctx, buffer, numeric)
        ctx.put(key, buffer)
    if text:
        ctx.text_in(text, pygame.Rect(rect.x, rect.y, label_width, rect.height), style.text_dim)
    focused = ctx.focused == key
    fill = style.frame_active if focused else ctx.frame_color(key, hovered)
    pygame.draw.rect(ctx.surface, fill, field)
    pygame.draw.rect(ctx.surface, style.accent if focused else style.border, field, 1)
    ctx.text_in(buffer + ("|" if focused else ""), field)
    return buffer


def _edit(ctx: ImguiContext, buffer: str, numeric: bool) -> str:
    for char in ctx.input.text:
        if not numeric or char.isdigit() or (char == "-" and not buffer):
            buffer += char
    for key in ctx.input.keys:
        if key == pygame.K_BACKSPACE:
            buffer = buffer[:-1]
        elif key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_ESCAPE):
            ctx.focused = None
    return buffer
