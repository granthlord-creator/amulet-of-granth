"""
Classes or Structs:
    BaseEffectsPlayer: Interface for loading and playing short sound effects.

Purpose:
    This module separates which sound to play from how it reaches the speakers.
    It lets the web page answer at once without changing anything on the desktop.
    Cooldowns, volumes and panning stay in the AudioService, so both sound the same.

Description:
    BaseEffectsPlayer is an abstract Strategy that is generic over its own kind of loaded sound.
    The AudioService keeps the loaded sounds in its SoundBank and hands them back to be played.
    Every method is called on the main thread only.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from pathlib import Path
from typing import Generic, TypeVar

import numpy as np

S = TypeVar("S")


class BaseEffectsPlayer(ABC, Generic[S]):
    @abstractmethod
    def load(self, path: Path) -> S:
        """A playable sound from a recording."""

    @abstractmethod
    def convert(self, clip: np.ndarray) -> S:
        """A playable sound from a synthesized stereo clip."""

    @abstractmethod
    def play(self, sound: S, left: float, right: float) -> bool:
        """Start the sound with a volume for each ear; False when it could not start."""

    @abstractmethod
    def stop(self) -> None:
        """Silence every effect, because the game is closing."""
