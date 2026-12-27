"""
Classes or Structs:
    ImguiStyle: Frozen colours and sizes shared by every immediate-mode widget.

Purpose:
    This module keeps the debug panel's look in one place.
    Widgets read row height, padding and colours from it instead of hard-coding them.
    A test or a later theme can pass a different style without touching any widget.

Description:
    ImguiStyle is a frozen slotted dataclass with sensible dark defaults.
    The ImguiContext owns one style instance and widgets reach it through the context.
    It holds plain values only, so it is safe to share.
"""

from __future__ import annotations

from dataclasses import dataclass

from aog.core.types import Color


@dataclass(frozen=True, slots=True)
class ImguiStyle:
    row_height: int = 22
    padding: int = 8
    spacing: int = 4
    background: Color = (22, 20, 28)
    frame: Color = (44, 40, 56)
    frame_hot: Color = (66, 60, 84)
    frame_active: Color = (96, 84, 130)
    accent: Color = (240, 200, 90)
    text: Color = (236, 232, 224)
    text_dim: Color = (150, 145, 140)
    header: Color = (60, 46, 90)
    selection: Color = (80, 70, 40)
    border: Color = (90, 80, 110)
    scroll_step: int = 3
