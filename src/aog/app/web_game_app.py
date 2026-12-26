"""
Classes or Structs:
    WebGameApp: Runs the game inside a web page, one browser frame at a time.

Purpose:
    This module lets the same Python game run in a browser through Pyodide.
    A web page must get control back after every frame, or it freezes.
    Browsers also have no threads for Python, so background jobs run between frames.

Description:
    WebGameApp drives a GameApp by composition and awaits the page before every frame.
    Jobs go to a CooperativeExecutor, and one runs after each picture has reached the screen.
    Everything runs on the browser's main thread.
"""

from __future__ import annotations

import time
from collections.abc import Awaitable, Callable

from aog.app.app_config import LaunchOptions
from aog.app.game_app import GameApp
from aog.audio.effects import BaseEffectsPlayer
from aog.concurrency.cooperative_executor import CooperativeExecutor
from aog.concurrency.task_runner import TaskRunner
from aog.rendering.constants import FPS

# The page mixes music between frames, so it needs a longer buffer than the desktop.
# Sound effects do not wait for it, because the browser plays them itself.
WEB_MIXER_BUFFER = 2048
# Fast screens refresh more often than the game draws; slightly early frames still count.
MIN_FRAME_TIME = 0.9 / FPS


class WebGameApp:
    def __init__(
        self,
        options: LaunchOptions,
        next_frame: Callable[[], Awaitable[object]],
        effects: BaseEffectsPlayer,
    ) -> None:
        self._game = GameApp(options)
        self._next_frame = next_frame
        self._effects = effects
        self._jobs = CooperativeExecutor()

    async def run(self) -> None:
        self._game.start(
            TaskRunner(executor=self._jobs),
            flags=0,
            mixer_buffer=WEB_MIXER_BUFFER,
            effects=self._effects,
        )
        try:
            last = time.perf_counter()
            playing = True
            while playing:
                await self._next_frame()
                now = time.perf_counter()
                if now - last < MIN_FRAME_TIME:
                    continue
                elapsed, last = now - last, now
                self._jobs.run_next()
                playing = self._game.frame(elapsed)
        finally:
            self._game.stop()

    def suspend(self) -> None:
        """Save at once, because a hidden tab gets no more frames and may be closed."""
        self._game.suspend()
        while self._jobs.run_next():
            pass
