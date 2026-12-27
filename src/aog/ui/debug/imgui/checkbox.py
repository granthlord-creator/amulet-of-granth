"""
Classes or Structs:
    None

Purpose:
    This module draws an on and off toggle in the immediate-mode panel.
    God mode and frozen monsters are switched with it in the debug arena.
    The caller owns the value and receives the new value on the same frame.

Description:
    The checkbox function draws a box with a tick and a label in one layout row.
    Clicking anywhere on the row flips the value that was passed in.
    It keeps no state, so the caller decides whether the change is applied.
"""

from __future__ import annotations

import pygame

from aog.ui.debug.imgui.imgui_context import ImguiContext


def checkbox(ctx: ImguiContext, text: str, value: bool, widget_id: str | None = None) -> bool:
    style = ctx.style
    rect = ctx.layout.next_rect(style.row_height)
    key = widget_id or f"checkbox:{text}"
    hovered, clicked = ctx.interact(key, rect)
    box = pygame.Rect(rect.x, rect.y + 2, rect.height - 4, rect.height - 4)
    pygame.draw.rect(ctx.surface, ctx.frame_color(key, hovered), box)
    pygame.draw.rect(ctx.surface, style.border, box, 1)
    if value:
        pygame.draw.rect(ctx.surface, style.accent, box.inflate(-8, -8))
    ctx.text_in(text, pygame.Rect(box.right + 4, rect.y, rect.width - box.width - 4, rect.height))
    return not value if clicked else value
