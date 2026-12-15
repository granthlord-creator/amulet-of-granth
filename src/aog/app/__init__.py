"""
Classes or Structs:
    None

Purpose:
    This package starts the game and wires its services together.
    It opens the window, builds shared services and runs the main loop.
    The repository's main.py only calls into this package.

Description:
    LaunchOptions carries command line choices and AppServices holds shared services for injection.
    GameApp owns the pygame window, the frame loop and the GameStateMachine.
    GameApp is imported from its own module so screens can import services without a cycle.
"""

from __future__ import annotations

from aog.app.app_config import LaunchOptions, ScriptStep
from aog.app.app_services import AppServices
from aog.app.game_assets import GameAssets

__all__ = ["AppServices", "GameAssets", "LaunchOptions", "ScriptStep"]
