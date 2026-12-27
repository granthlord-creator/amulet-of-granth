"""
Classes or Structs:
    None

Purpose:
    This module combines layers into finished sounds and keeps their levels in check.
    Hits are built from several layers that start a few milliseconds apart.
    Saturation and normalization give every clip a predictable, punchy loudness.

Description:
    The overlay function sums timed layers into one buffer, and place adds a clip into a larger one.
    Equal-power panning turns mono into stereo, and soft_clip saturates with tanh for weight.
    The finish function trims silence and returns a read-only float32 array safe to share across
    threads.
"""

from __future__ import annotations

import numpy as np

from aog.audio.constants import SAMPLE_RATE
from aog.audio.dsp.envelopes import fade_edges

SILENCE = 1e-3


def overlay(layers: list[tuple[float, np.ndarray]]) -> np.ndarray:
    """Sum (start_seconds, signal) layers into one buffer long enough for all of them."""
    starts = [int(start * SAMPLE_RATE) for start, _ in layers]
    length = max(start + len(signal) for start, (_, signal) in zip(starts, layers))
    shape = (length, 2) if any(s.ndim == 2 for _, s in layers) else (length,)
    out = np.zeros(shape)
    for start, (_, signal) in zip(starts, layers):
        if out.ndim == 2 and signal.ndim == 1:
            signal = signal[:, None]
        out[start : start + len(signal)] += signal
    return out


def place(target: np.ndarray, clip: np.ndarray, start: int) -> None:
    """Add clip into target at sample `start`, cutting what does not fit."""
    if start >= len(target):
        return
    end = min(len(target), start + len(clip))
    target[start:end] += clip[: end - start]


def pan_mono(signal: np.ndarray, pan: float) -> np.ndarray:
    """Equal-power pan from -1 (left) to 1 (right)."""
    angle = (np.clip(pan, -1.0, 1.0) + 1.0) * np.pi / 4.0
    return np.stack([signal * np.cos(angle), signal * np.sin(angle)], axis=1) * np.sqrt(2.0)


def soft_clip(signal: np.ndarray, drive: float) -> np.ndarray:
    peak = np.max(np.abs(signal)) or 1.0
    return np.tanh(signal / peak * drive) / np.tanh(drive)


def normalize(signal: np.ndarray, peak: float) -> np.ndarray:
    top = np.max(np.abs(signal))
    return signal if top <= 0 else signal * (peak / top)


def trim_tail(signal: np.ndarray) -> np.ndarray:
    level = np.abs(signal).max(axis=1) if signal.ndim == 2 else np.abs(signal)
    loud = np.nonzero(level > SILENCE * (level.max() or 1.0))[0]
    return signal[: (loud[-1] + 1) if len(loud) else 1]


def repitch(signal: np.ndarray, ratio: float) -> np.ndarray:
    """Resample so the clip plays `ratio` times higher and shorter."""
    if abs(ratio - 1.0) < 1e-6:
        return signal
    positions = np.arange(0.0, len(signal) - 1, ratio)
    index = np.arange(len(signal))
    if signal.ndim == 1:
        return np.interp(positions, index, signal)
    return np.stack([np.interp(positions, index, signal[:, c]) for c in range(2)], axis=1)


def finish(signal: np.ndarray) -> np.ndarray:
    trimmed = fade_edges(np.array(trim_tail(signal)), 0.0005, 0.02)
    clip = np.ascontiguousarray(trimmed, dtype=np.float32)
    clip.setflags(write=False)
    return clip
