"""
Classes or Structs:
    None

Purpose:
    This module draws a whole-number field in the immediate-mode panel.
    Tile coordinates for spawning are typed into such fields.
    The caller always gets a valid integer back, even while the field is half typed.

Description:
    The input_int function wraps input_text in numeric mode under the same id.
    While the field is not focused its buffer follows the value passed in.
    An empty or lone minus buffer falls back to that value.
"""

from __future__ import annotations

from aog.ui.debug.imgui.imgui_context import ImguiContext
from aog.ui.debug.imgui.input_text import input_text


def input_int(ctx: ImguiContext, widget_id: str, text: str, value: int) -> int:
    key = f"text:{widget_id}"
    if ctx.focused != key:
        ctx.put(key, str(value))
    typed = input_text(ctx, widget_id, text, numeric=True, initial=str(value))
    try:
        return int(typed)
    except ValueError:
        return value
