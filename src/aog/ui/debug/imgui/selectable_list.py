"""
Classes or Structs:
    None

Purpose:
    This module draws a scrollable, filterable list where one entry can be selected.
    Monsters, spells, item kinds and items are all chosen from such lists in the debug panel.
    Long lists stay usable thanks to the text filter and the mouse wheel.

Description:
    The selectable_list function draws an optional filter field and then a clipped window of rows.
    Selection and scroll offset live in the context's retained map under the list's id.
    It returns the selected key on the same frame, or None when nothing is selected.
"""

from __future__ import annotations

from collections.abc import Sequence

import pygame

from aog.ui.debug.imgui.imgui_context import ImguiContext
from aog.ui.debug.imgui.input_text import input_text

Entry = tuple[str, str]


def selectable_list(
    ctx: ImguiContext,
    widget_id: str,
    entries: Sequence[Entry],
    rows: int = 8,
    filtered: bool = True,
) -> str | None:
    style = ctx.style
    query = input_text(ctx, f"{widget_id}.filter", "Filter").strip().lower() if filtered else ""
    shown = [e for e in entries if query in e[0].lower() or query in e[1].lower()]
    scroll_key, select_key = f"list:{widget_id}.scroll", f"list:{widget_id}.selected"
    selected: str | None = ctx.get(select_key, None)
    box = ctx.layout.next_rect(rows * style.row_height + 2)
    hovered, _ = ctx.interact(f"list:{widget_id}", box)
    limit = max(0, len(shown) - rows)
    scroll = min(int(ctx.get(scroll_key, 0)), limit)
    if hovered and ctx.input.wheel:
        scroll = min(max(0, scroll - ctx.input.wheel * style.scroll_step), limit)
        ctx.wheel_used = True
    ctx.put(scroll_key, scroll)
    pygame.draw.rect(ctx.surface, style.frame, box)
    old_clip = ctx.surface.get_clip()
    ctx.surface.set_clip(box.clip(old_clip))
    height = style.row_height
    for row, (key, text) in enumerate(shown[scroll : scroll + rows]):
        rect = pygame.Rect(box.x + 1, box.y + 1 + row * height, box.width - 2, height)
        row_hovered, clicked = ctx.interact(f"list:{widget_id}:{key}", rect)
        if clicked:
            selected = key
            ctx.put(select_key, key)
        chosen = key == selected
        if chosen or row_hovered:
            pygame.draw.rect(ctx.surface, style.selection if chosen else style.frame_hot, rect)
        ctx.text_in(text, rect, style.accent if chosen else style.text)
    ctx.surface.set_clip(old_clip)
    pygame.draw.rect(ctx.surface, style.border, box, 1)
    return selected
