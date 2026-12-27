"""
Classes or Structs:
    None

Purpose:
    This module colours noise and tones by removing or boosting frequency ranges.
    Filtered noise is the raw material of whooshes, flesh impacts, wind and paper.
    Doing it in the frequency domain avoids slow per-sample Python loops.

Description:
    The band, resonate and tilt functions build smooth masks on a log-frequency scale and apply
    them with numpy's real FFT.
    The sweep function moves a band over time with windowed overlap-add blocks.
    All filters are zero-phase, which keeps transients sharp and punchy.
"""

from __future__ import annotations

from collections.abc import Callable

import numpy as np

from aog.audio.constants import SAMPLE_RATE

SWEEP_BLOCK = 1024


def _octaves(freqs: np.ndarray, edge: float) -> np.ndarray:
    return np.log2(np.maximum(freqs, 1.0) / max(edge, 1.0))


def fast_length(n: int) -> int:
    """Smallest 2^a * 3^b * 5^c at or above n; FFTs of such sizes are fast."""
    best = 1 << max(0, (n - 1).bit_length())
    five = 1
    while five < best:
        three = five
        while three < best:
            size = three
            while size < n:
                size *= 2
            best = min(best, size)
            three *= 3
        five *= 5
    return best


def _apply(signal: np.ndarray, mask_of: Callable[[np.ndarray], np.ndarray]) -> np.ndarray:
    size = fast_length(len(signal))
    spectrum = np.fft.rfft(signal, n=size, axis=0)
    mask = mask_of(np.fft.rfftfreq(size, 1.0 / SAMPLE_RATE))
    if signal.ndim == 2:
        mask = mask[:, None]
    return np.fft.irfft(spectrum * mask, n=size, axis=0)[: len(signal)]


def band_mask(
    freqs: np.ndarray, low: float = 0.0, high: float | None = None, slope: float = 3.0
) -> np.ndarray:
    """Gain per frequency; slope is how many octaves-per-e the edges fall."""
    mask = np.ones_like(freqs)
    if low > 0:
        mask *= 1.0 / (1.0 + np.exp(-_octaves(freqs, low) * slope * 2.0))
    if high is not None:
        mask *= 1.0 / (1.0 + np.exp(_octaves(freqs, high) * slope * 2.0))
    return mask


def band(
    signal: np.ndarray, low: float = 0.0, high: float | None = None, slope: float = 3.0
) -> np.ndarray:
    return _apply(signal, lambda f: band_mask(f, low, high, slope))


def lowpass(signal: np.ndarray, cutoff: float, slope: float = 3.0) -> np.ndarray:
    return band(signal, 0.0, cutoff, slope)


def highpass(signal: np.ndarray, cutoff: float, slope: float = 3.0) -> np.ndarray:
    return band(signal, cutoff, None, slope)


def resonate(signal: np.ndarray, center: float, width: float, gain: float) -> np.ndarray:
    """Add a bell-shaped boost of `gain` at `center`, `width` octaves wide."""

    def mask(freqs: np.ndarray) -> np.ndarray:
        return 1.0 + gain * np.exp(-((_octaves(freqs, center) / width) ** 2))

    return _apply(signal, mask)


def sweep(signal: np.ndarray, start_hz: float, end_hz: float, width: float) -> np.ndarray:
    """A band `width` octaves wide that glides from start_hz to end_hz over the signal."""
    n = len(signal)
    hop = SWEEP_BLOCK // 2
    window = np.hanning(SWEEP_BLOCK + 1)[:-1]
    padded = np.concatenate([np.zeros(hop), signal, np.zeros(SWEEP_BLOCK)])
    out = np.zeros_like(padded)
    freqs = np.fft.rfftfreq(SWEEP_BLOCK, 1.0 / SAMPLE_RATE)
    blocks = max(1, (len(padded) - SWEEP_BLOCK) // hop + 1)
    for index in range(blocks):
        start = index * hop
        center = start_hz * (end_hz / start_hz) ** min(1.0, index / max(1, blocks - 1))
        mask = np.exp(-((_octaves(freqs, center) / width) ** 2))
        chunk = np.fft.rfft(padded[start : start + SWEEP_BLOCK] * window)
        out[start : start + SWEEP_BLOCK] += np.fft.irfft(chunk * mask, n=SWEEP_BLOCK)
    return out[hop : hop + n]
