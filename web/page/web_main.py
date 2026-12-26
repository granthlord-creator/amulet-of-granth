"""
Classes or Structs:
    None

Purpose:
    This script starts the game inside the web page.
    It plays the part main.py plays on the desktop.
    The page's boot.js calls it once Python and the game are loaded.

Description:
    The create_game function builds a WebGameApp, whose run method the page awaits.
    The page passes in next_frame, which waits for the next picture, and its own sound player.
    Everything runs on the browser's main thread.
"""

from __future__ import annotations

import logging
from collections.abc import Awaitable, Callable

from aog.app.app_config import LaunchOptions
from aog.app.web_game_app import WebGameApp
from aog.audio.effects.web_effects_player import BrowserEffectsProtocol, WebEffectsPlayer


def create_game(
    next_frame: Callable[[], Awaitable[object]], effects: BrowserEffectsProtocol
) -> WebGameApp:
    logging.basicConfig(level=logging.WARNING, format="%(levelname)s %(name)s: %(message)s")
    return WebGameApp(LaunchOptions(), next_frame, WebEffectsPlayer(effects))
