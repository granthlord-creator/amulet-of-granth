"""
Classes or Structs:
    None

Purpose:
    This package draws the debug arena's tools in their own operating system window.
    The tools spawn monsters, grant spells and gear, flip cheats and set the character's growth.
    They are built with a small immediate-mode toolkit kept in the imgui sub-package.

Description:
    DebugPanel is a Composite of sections that act only through DebugHostProtocol commands.
    DebugWindow wraps a second pygame-ce Window and OffscreenDebugWindow replaces it in tests.
    The module re-exports the panel, both windows and the two Protocols.
"""

from __future__ import annotations

from aog.ui.debug.debug_host_protocol import DebugHostProtocol
from aog.ui.debug.debug_panel import DebugPanel
from aog.ui.debug.debug_window import DebugWindow
from aog.ui.debug.debug_window_protocol import DebugWindowProtocol
from aog.ui.debug.offscreen_debug_window import OffscreenDebugWindow

__all__ = [
    "DebugHostProtocol",
    "DebugPanel",
    "DebugWindow",
    "DebugWindowProtocol",
    "OffscreenDebugWindow",
]
