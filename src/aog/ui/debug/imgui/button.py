"""
Classes or Structs:
    None

Purpose:
    This module draws a clickable button in the immediate-mode panel.
    The call returns True on the frame the button is clicked, so actions follow it directly.
    Disabled buttons are drawn dimmed and never report a click.

Description:
    The button function takes a rectangle from the layout and uses ImguiContext.interact.
    The id defaults to the label, and an explicit id separates buttons with equal labels.
    No state is kept outside the context, as immediate mode requires.
"""

from __future__ import annotations

import pygame

from aog.ui.debug.imgui.imgui_context import ImguiContext


def button(
    ctx: ImguiContext, text: str, widget_id: str | None = None, enabled: bool = True
) -> bool:
    style = ctx.style
    rect = ctx.layout.next_rect(style.row_height)
    hovered, clicked = ctx.interact(widget_id or f"button:{text}", rect)
    fill = ctx.frame_color(widget_id or f"button:{text}", hovered and enabled)
    pygame.draw.rect(ctx.surface, fill if enabled else style.background, rect)
    pygame.draw.rect(ctx.surface, style.border, rect, 1)
    image = ctx.font.render(text, True, style.text if enabled else style.text_dim)
    ctx.surface.blit(image, image.get_rect(center=rect.center))
    return clicked and enabled
