"""
Classes or Structs:
    None

Purpose:
    This module draws a section header that can be opened and closed.
    The debug panel groups spawning, spells, the armory and cheats under such headers.
    Closed sections save space in a window that holds many tools.

Description:
    The collapsing_header function keeps the open flag in the context's retained map.
    Clicking the header flips that flag and the call returns the flag for the same frame.
    The caller draws the section's widgets only when the call returns True.
"""

from __future__ import annotations

import pygame

from aog.ui.debug.imgui.imgui_context import ImguiContext


def collapsing_header(ctx: ImguiContext, text: str, default_open: bool = False) -> bool:
    style = ctx.style
    key = f"header:{text}"
    is_open = bool(ctx.get(key, default_open))
    rect = ctx.layout.next_rect(style.row_height + 2)
    hovered, clicked = ctx.interact(key, rect)
    if clicked:
        is_open = not is_open
        ctx.put(key, is_open)
    pygame.draw.rect(ctx.surface, style.frame_hot if hovered else style.header, rect)
    ctx.text_in(("v " if is_open else "> ") + text, rect, style.accent)
    return is_open
