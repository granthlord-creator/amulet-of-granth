"""
Classes or Structs:
    None

Purpose:
    This package holds the screens of the debug arena, opened from the title screen.
    The tester picks a race and class, the arena is built, and then it is played with tools.
    Nothing in this package ever writes a save file.

Description:
    The select, loading and playing screens are States created by the StateFactory.
    ArenaTimelineFactory and BuildArenaJob build the arena run through the normal Timeline.
    DebugController adapts the PlayerController to the panel's DebugHostProtocol.
"""

from __future__ import annotations

from aog.states.debug.arena_timeline_factory import ArenaTimelineFactory
from aog.states.debug.build_arena_job import BuildArenaJob
from aog.states.debug.debug_character_select_state import DebugCharacterSelectState
from aog.states.debug.debug_controller import DebugController, PendingSpawn
from aog.states.debug.debug_loading_state import DebugLoadingState
from aog.states.debug.debug_playing_state import DebugPlayingState

__all__ = [
    "ArenaTimelineFactory",
    "BuildArenaJob",
    "DebugCharacterSelectState",
    "DebugController",
    "DebugLoadingState",
    "DebugPlayingState",
    "PendingSpawn",
]
