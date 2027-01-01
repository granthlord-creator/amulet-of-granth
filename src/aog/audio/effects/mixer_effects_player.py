"""
Classes or Structs:
    MixerEffectsPlayer: Plays sound effects through pygame's mixer.

Purpose:
    This module is how the desktop game plays its sound effects.
    The mixer has its own thread there, so a small buffer is enough and sounds start at once.
    It shares the mixer with the music, which keeps its own reserved channels.

Description:
    MixerEffectsPlayer is the BaseEffectsPlayer Strategy for pygame Sounds.
    Synthesized clips go through the injected PcmConverter to match the open mixer.
    It is used only on the main thread, which owns the mixer.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pygame

from aog.audio.effects.base_effects_player import BaseEffectsPlayer
from aog.audio.pcm_converter import PcmConverter


class MixerEffectsPlayer(BaseEffectsPlayer[pygame.mixer.Sound]):
    def __init__(self, converter: PcmConverter) -> None:
        self._converter = converter

    def load(self, path: Path) -> pygame.mixer.Sound:
        return pygame.mixer.Sound(path)

    def convert(self, clip: np.ndarray) -> pygame.mixer.Sound:
        return self._converter.to_sound(clip)

    def play(self, sound: pygame.mixer.Sound, left: float, right: float) -> bool:
        channel = sound.play()
        if channel is None:
            return False
        channel.set_volume(left, right)
        return True

    def stop(self) -> None:
        pygame.mixer.stop()
