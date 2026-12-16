"""
Classes or Structs:
    None

Purpose:
    This module shapes how loud a sound is over time.
    Punchy hits need instant attacks and fast decays, while drones need slow swells.
    Sharing the shapes keeps every recipe's dynamics consistent.

Description:
    Each function returns a float64 gain curve of the requested length in samples or seconds.
    Exponential decays use a time constant tau in seconds, which is how long a fall to 37% takes.
    The fade_edges helper removes clicks at the start and end of any buffer in place.
"""

from __future__ import annotations

import numpy as np

from aog.audio.constants import SAMPLE_RATE
from aog.audio.dsp.oscillators import sample_count


def exp_decay(seconds: float, tau: float) -> np.ndarray:
    t = np.arange(sample_count(seconds)) / SAMPLE_RATE
    return np.exp(-t / max(tau, 1e-4))


def attack_decay(seconds: float, attack: float, tau: float) -> np.ndarray:
    n = sample_count(seconds)
    rise = min(n, max(1, int(attack * SAMPLE_RATE)))
    env = exp_decay(seconds, tau)
    env[:rise] *= np.linspace(0.0, 1.0, rise)
    return env


def swell(seconds: float, attack: float, release: float, curve: float = 2.0) -> np.ndarray:
    """Slow rise, hold and fall; curve above 1 eases in and out."""
    n = sample_count(seconds)
    env = np.ones(n)
    rise = min(n, int(attack * SAMPLE_RATE))
    fall = min(n - rise, int(release * SAMPLE_RATE))
    if rise:
        env[:rise] = np.linspace(0.0, 1.0, rise) ** curve
    if fall:
        env[n - fall :] = np.linspace(1.0, 0.0, fall) ** curve
    return env


def fade_edges(signal: np.ndarray, fade_in: float = 0.001, fade_out: float = 0.01) -> np.ndarray:
    n = len(signal)
    head = min(n, int(fade_in * SAMPLE_RATE))
    tail = min(n, int(fade_out * SAMPLE_RATE))
    shape = (-1, 1) if signal.ndim == 2 else (-1,)
    if head:
        signal[:head] *= np.linspace(0.0, 1.0, head).reshape(shape)
    if tail:
        signal[n - tail :] *= np.linspace(1.0, 0.0, tail).reshape(shape)
    return signal
