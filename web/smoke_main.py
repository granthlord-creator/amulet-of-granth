"""
Classes or Structs:
    None

Purpose:
    This script starts a short scripted run inside the web page instead of the normal game.
    It proves that a run starts, plays turns and draws in a real browser.
    It is never shipped with the page, so players can't start it by accident.

Description:
    The browser check serves this file to the page in place of web_main.py.
    It has the same create_game function but passes smoke test options to WebGameApp.
    The SmokeTestDriver then waits a turn, peeks and ends the run after its frames.
"""

from __future__ import annotations

from collections.abc import Awaitable, Callable

from aog.app.app_config import LaunchOptions, ScriptStep
from aog.app.web_game_app import WebGameApp
from aog.audio.effects.web_effects_player import BrowserEffectsProtocol, WebEffectsPlayer

SMOKE_FRAMES = 90
SMOKE_SEED = 1


def create_game(
    next_frame: Callable[[], Awaitable[object]], effects: BrowserEffectsProtocol
) -> WebGameApp:
    options = LaunchOptions(
        seed=SMOKE_SEED,
        max_frames=SMOKE_FRAMES,
        script=(ScriptStep("action", ("wait",)), ScriptStep("peek", True)),
    )
    return WebGameApp(options, next_frame, WebEffectsPlayer(effects))
