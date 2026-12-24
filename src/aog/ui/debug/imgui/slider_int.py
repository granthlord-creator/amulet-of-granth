"""
Classes or Structs:
    None

Purpose:
    This module draws an integer slider in the immediate-mode panel.
    Levels, stats, spawn depth and ring sizes are chosen with it.
    Dragging, clicking or turning the mouse wheel over it changes the value.

Description:
    The slider_int function maps the mouse x position to a value while the slider is active.
    The context's active id keeps the drag going even when the mouse leaves the bar.
    The returned value is always clamped to the low and high bounds.
"""

from __future__ import annotations

import pygame

from aog.ui.debug.imgui.imgui_context import ImguiContext


def slider_int(
    ctx: ImguiContext, text: str, value: int, low: int, high: int, widget_id: str | None = None
) -> int:
    style = ctx.style
    rect = ctx.layout.next_rect(style.row_height)
    key = widget_id or f"slider:{text}"
    hovered, _ = ctx.interact(key, rect)
    if ctx.active == key and ctx.input.down and high > low:
        ratio = (ctx.input.mouse[0] - rect.x) / max(1, rect.width)
        value = low + round(min(max(ratio, 0.0), 1.0) * (high - low))
    elif hovered and ctx.input.wheel:
        value += ctx.input.wheel
        ctx.wheel_used = True
    value = min(max(value, low), high)
    pygame.draw.rect(ctx.surface, ctx.frame_color(key, hovered), rect)
    if high > low:
        filled = rect.width * (value - low) // (high - low)
        pygame.draw.rect(ctx.surface, style.header, (rect.x, rect.y, filled, rect.height))
    pygame.draw.rect(ctx.surface, style.border, rect, 1)
    ctx.text_in(f"{text}: {value}", rect)
    return value
