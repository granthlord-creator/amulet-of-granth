"""
Classes or Structs:
    PcmConverter: Turns synthesized float clips into pygame Sound objects for the open mixer.

Purpose:
    This module bridges the numpy audio world and pygame's mixer.
    The mixer may open at a different sample rate, sample format or channel count than requested.
    Converting here means recipes and music never care about the sound card's settings.

Description:
    PcmConverter is an Adapter built from pygame.mixer.get_init on the main thread.
    It resamples, remixes channels and converts to the mixer's integer or float format.
    It must only be used on the main thread, because pygame Sounds belong to the mixer.
"""

from __future__ import annotations

import numpy as np
import pygame

from aog.audio.constants import SAMPLE_RATE
from aog.audio.dsp.mixing import repitch


class PcmConverter:
    def __init__(self, frequency: int, size: int, channels: int) -> None:
        self._frequency = frequency
        self._size = size
        self._channels = channels

    @classmethod
    def from_mixer(cls) -> PcmConverter:
        frequency, size, channels = pygame.mixer.get_init()
        return cls(frequency, size, channels)

    def to_array(self, clip: np.ndarray) -> np.ndarray:
        data = np.asarray(clip, dtype=np.float64)
        if self._frequency != SAMPLE_RATE:
            data = repitch(data, SAMPLE_RATE / self._frequency)
        if self._channels == 1:
            data = data.mean(axis=1)
        elif self._channels > 2:
            extra = np.zeros((len(data), self._channels - 2))
            data = np.concatenate([data, extra], axis=1)
        data = np.clip(data, -1.0, 1.0)
        bits = abs(self._size)
        if bits == 32:
            return np.ascontiguousarray(data, dtype=np.float32)
        if bits == 8:
            if self._size < 0:
                return np.ascontiguousarray(data * 127, dtype=np.int8)
            return np.ascontiguousarray(data * 127 + 128, dtype=np.uint8)
        if self._size > 0:
            return np.ascontiguousarray(data * 32767 + 32768, dtype=np.uint16)
        return np.ascontiguousarray(data * 32767, dtype=np.int16)

    def to_sound(self, clip: np.ndarray) -> pygame.mixer.Sound:
        return pygame.sndarray.make_sound(self.to_array(clip))
