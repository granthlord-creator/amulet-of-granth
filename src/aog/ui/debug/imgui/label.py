"""
Classes or Structs:
    None

Purpose:
    This module draws a line of plain text in the immediate-mode panel.
    Labels show headings, numbers and hints between the interactive widgets.
    A colour can be given to highlight warnings or values.

Description:
    The label function asks the layout for one row and draws the text inside it.
    It returns nothing because labels cannot be interacted with.
    Like every widget it is called each frame and keeps no state of its own.
"""

from __future__ import annotations

from aog.core.types import Color
from aog.ui.debug.imgui.imgui_context import ImguiContext


def label(ctx: ImguiContext, text: str, color: Color | None = None) -> None:
    rect = ctx.layout.next_rect(ctx.style.row_height)
    ctx.text_in(text, rect, color or ctx.style.text)
