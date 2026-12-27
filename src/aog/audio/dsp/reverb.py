"""
Classes or Structs:
    None

Purpose:
    This module places sounds in a space, from a stone room to a vast cavern hall.
    Reverb is what makes a dry synthesized hit sound like it happened in a dungeon.
    The same impulse responses are shared by every sound rendered in one job.

Description:
    The impulse functions build stereo impulse responses from decorrelated noise split into three
    bands, where higher bands die sooner like real stone halls.
    The convolve function uses one large real FFT per channel instead of a slow loop.
    The add_reverb function mixes a wet copy under the dry signal and keeps the reverb tail.
"""

from __future__ import annotations

import numpy as np

from aog.audio.constants import SAMPLE_RATE
from aog.audio.dsp.filters import band, fast_length
from aog.audio.dsp.oscillators import sample_count, time_axis

BAND_EDGES = ((0.0, 700.0), (700.0, 3500.0), (3500.0, None))
BAND_DECAY = (1.0, 0.65, 0.35)
EARLY_REFLECTIONS = 9


def impulse_response(
    rng: np.random.Generator, seconds: float, decay: float, predelay: float, early: float
) -> np.ndarray:
    """Stereo impulse response; decay is the low-band time constant in seconds."""
    t = time_axis(seconds)
    ir = np.zeros((len(t), 2))
    for channel in range(2):
        noise = rng.standard_normal(len(t))
        for (low, high), scale in zip(BAND_EDGES, BAND_DECAY):
            ir[:, channel] += band(noise, low, high) * np.exp(-t / (decay * scale))
        for _ in range(EARLY_REFLECTIONS):
            at = int(rng.uniform(predelay, predelay + 0.06) * SAMPLE_RATE)
            if at < len(t):
                ir[at, channel] += early * rng.uniform(-1.0, 1.0)
    lead = sample_count(predelay)
    ir[:lead] = 0.0
    fade = min(len(t), sample_count(0.004))
    ir[lead : lead + fade] *= np.linspace(0.0, 1.0, fade)[:, None]
    return ir / np.sqrt(np.sum(ir**2) / 2.0)


def room_impulse(rng: np.random.Generator) -> np.ndarray:
    """A small stone room: short, dense and dark."""
    return impulse_response(rng, 0.9, 0.17, 0.008, 0.35)


def hall_impulse(rng: np.random.Generator, seconds: float = 4.5) -> np.ndarray:
    """A vast vaulted hall for music and big magic."""
    return impulse_response(rng, seconds, 0.95, 0.028, 0.2)


def convolve(signal: np.ndarray, ir: np.ndarray) -> np.ndarray:
    """Convolve a mono or stereo signal with a stereo impulse response."""
    stereo = signal if signal.ndim == 2 else np.repeat(signal[:, None], 2, axis=1)
    size = len(stereo) + len(ir) - 1
    fft_size = fast_length(size)
    out = np.empty((size, 2))
    for channel in range(2):
        spectrum = np.fft.rfft(stereo[:, channel], fft_size) * np.fft.rfft(ir[:, channel], fft_size)
        out[:, channel] = np.fft.irfft(spectrum, fft_size)[:size]
    return out


def add_reverb(dry: np.ndarray, ir: np.ndarray, wet: float) -> np.ndarray:
    """Dry stereo plus a wet copy; the result is longer by the impulse length."""
    out = convolve(dry, ir) * wet
    out[: len(dry)] += dry
    return out
