"""
Classes or Structs:
    BrowserEffectsProtocol: The part of the page's JavaScript that plays sounds.
    WebEffectsPlayer: Plays sound effects through the browser's own audio.

Purpose:
    This module makes sound effects start at once in the web version.
    The mixer shares one thread with the game there and needs a long buffer, which is heard as lag.
    The browser plays sounds on its own audio thread, so a slow frame cannot make them crackle.

Description:
    WebEffectsPlayer is an Adapter that fits the page's effects.js to BaseEffectsPlayer.
    A loaded sound is only a number, and the page keeps the decoded audio behind it.
    The browser decodes in the background, so a sound stays silent until it is ready.
"""

from __future__ import annotations

from pathlib import Path
from typing import Protocol

import numpy as np

from aog.audio.constants import SAMPLE_RATE
from aog.audio.effects.base_effects_player import BaseEffectsPlayer


class BrowserEffectsProtocol(Protocol):
    def load(self, path: str) -> int: ...

    def add(self, samples: np.ndarray, rate: int) -> int: ...

    def play(self, sound: int, left: float, right: float) -> bool: ...

    def stop(self) -> None: ...


class WebEffectsPlayer(BaseEffectsPlayer[int]):
    def __init__(self, browser: BrowserEffectsProtocol) -> None:
        self._browser = browser

    def load(self, path: Path) -> int:
        return self._browser.load(str(path))

    def convert(self, clip: np.ndarray) -> int:
        """The browser wants one row of samples per ear."""
        rows = np.ascontiguousarray(np.clip(clip, -1.0, 1.0).T, dtype=np.float32)
        return self._browser.add(rows, SAMPLE_RATE)

    def play(self, sound: int, left: float, right: float) -> bool:
        return self._browser.play(sound, left, right)

    def stop(self) -> None:
        self._browser.stop()
