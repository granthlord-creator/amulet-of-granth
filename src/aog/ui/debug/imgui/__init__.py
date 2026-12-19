"""
Classes or Structs:
    None

Purpose:
    This package is a small immediate-mode widget toolkit for the debug window.
    Each frame the panel calls widget functions that draw and return their result at once.
    It keeps debug tools quick to write without retained widget objects.

Description:
    ImguiContext holds input, hot, active and focused ids and all retained values.
    Widgets such as button, checkbox, slider_int, input_text and selectable_list are functions.
    ImguiLayout places widgets in rows and columns, styled by the shared ImguiStyle.
"""

from __future__ import annotations

from aog.ui.debug.imgui.button import button
from aog.ui.debug.imgui.checkbox import checkbox
from aog.ui.debug.imgui.collapsing_header import collapsing_header
from aog.ui.debug.imgui.imgui_context import ImguiContext
from aog.ui.debug.imgui.imgui_input import ImguiInput
from aog.ui.debug.imgui.imgui_layout import ImguiLayout
from aog.ui.debug.imgui.imgui_style import ImguiStyle
from aog.ui.debug.imgui.input_int import input_int
from aog.ui.debug.imgui.input_text import input_text
from aog.ui.debug.imgui.label import label
from aog.ui.debug.imgui.selectable_list import selectable_list
from aog.ui.debug.imgui.slider_int import slider_int

__all__ = [
    "ImguiContext",
    "ImguiInput",
    "ImguiLayout",
    "ImguiStyle",
    "button",
    "checkbox",
    "collapsing_header",
    "input_int",
    "input_text",
    "label",
    "selectable_list",
    "slider_int",
]
