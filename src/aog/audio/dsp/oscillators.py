"""
Classes or Structs:
    None

Purpose:
    This module creates the raw waveforms every sound and instrument starts from.
    It offers noise, sines with gliding pitch, inharmonic partial banks and wavetables.
    Keeping them here means recipes only describe sounds, not how to make sine waves.

Description:
    Every function returns a mono float64 numpy array at SAMPLE_RATE.
    Pitch can be a number or an array, and phase is integrated with a cumulative sum.
    Wavetable playback interpolates one stored cycle, which is far cheaper than many sines.
"""

from __future__ import annotations

import numpy as np

from aog.audio.constants import SAMPLE_RATE

TAU = 2.0 * np.pi


def sample_count(seconds: float) -> int:
    return max(1, int(round(seconds * SAMPLE_RATE)))


def time_axis(seconds: float) -> np.ndarray:
    return np.arange(sample_count(seconds)) / SAMPLE_RATE


def white_noise(rng: np.random.Generator, seconds: float) -> np.ndarray:
    return rng.uniform(-1.0, 1.0, sample_count(seconds))


def glide(start_hz: float, end_hz: float, seconds: float, curve: float = 1.0) -> np.ndarray:
    """Exponential pitch path from start_hz to end_hz; curve below 1 drops faster."""
    position = np.linspace(0.0, 1.0, sample_count(seconds)) ** curve
    return start_hz * (end_hz / start_hz) ** position


def sine(freq: float | np.ndarray, seconds: float, phase: float = 0.0) -> np.ndarray:
    n = sample_count(seconds)
    hz = np.broadcast_to(np.asarray(freq, dtype=float), (n,))
    return np.sin(phase + TAU * np.cumsum(hz) / SAMPLE_RATE)


def partials(
    freqs: list[float], amps: list[float], decays: list[float], seconds: float
) -> np.ndarray:
    """A bank of decaying sines: bells, blade rings and other struck metal."""
    t = time_axis(seconds)
    out = np.zeros_like(t)
    for freq, amp, decay in zip(freqs, amps, decays):
        if freq < SAMPLE_RATE / 2:
            out += amp * np.sin(TAU * freq * t + freq) * np.exp(-t / decay)
    return out


def midi_to_hz(pitch: float) -> float:
    return 440.0 * 2.0 ** ((pitch - 69.0) / 12.0)


def build_wavetable(harmonic_amps: list[float], size: int = 4096) -> np.ndarray:
    phase = np.arange(size) / size
    table = np.zeros(size)
    for index, amp in enumerate(harmonic_amps, start=1):
        table += amp * np.sin(TAU * index * phase)
    return table / (np.max(np.abs(table)) or 1.0)


def play_wavetable(table: np.ndarray, freq: np.ndarray) -> np.ndarray:
    """Read one stored cycle at the given per-sample frequency."""
    phase = np.cumsum(freq / SAMPLE_RATE) % 1.0
    size = len(table)
    wrapped = np.append(table, table[0])
    return np.interp(phase * size, np.arange(size + 1), wrapped)
