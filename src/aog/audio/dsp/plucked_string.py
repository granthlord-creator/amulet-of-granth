"""
Classes or Structs:
    None

Purpose:
    This module synthesizes plucked strings, the voice of the lute in the music.
    The same pluck also brightens fanfares such as the level-up sound.
    A physical model sounds far more like wood and gut than a plain decaying sine.

Description:
    The pluck function implements Karplus-Strong synthesis with a delay line and averaging filter.
    It runs one whole period per numpy step, so a note costs a few hundred vector operations.
    The result is resampled to the exact pitch, because the delay line only has whole samples.
"""

from __future__ import annotations

import numpy as np

from aog.audio.constants import SAMPLE_RATE
from aog.audio.dsp.envelopes import fade_edges
from aog.audio.dsp.filters import lowpass

PLUCK_POSITION = 0.17


def pluck(
    rng: np.random.Generator, hz: float, seconds: float, brightness: float, ring_time: float
) -> np.ndarray:
    """A plucked string; brightness 0..1 sets the attack, ring_time the decay to 1/1000."""
    period = max(2, int(SAMPLE_RATE / hz - 0.5))
    rendered_hz = SAMPLE_RATE / (period + 0.5)
    ratio = hz / rendered_hz
    length = int(seconds * SAMPLE_RATE * ratio) + period + 2
    excite = rng.uniform(-1.0, 1.0, period)
    excite = lowpass(excite, 800 + 9000 * brightness)
    excite -= np.roll(excite, int(period * PLUCK_POSITION))
    gain = 10.0 ** (-3.0 / (ring_time * rendered_hz))
    out = np.empty(length)
    out[:period] = excite
    for start in range(period, length, period):
        end = min(length, start + period)
        span = end - start
        newer = out[start - period : start - period + span]
        older = (
            out[start - period - 1 : start - period - 1 + span]
            if start > period
            else np.roll(out[:period], 1)[:span]
        )
        out[start:end] = 0.5 * (newer + older) * gain
    positions = np.arange(0.0, length - 1, ratio)
    tone = np.interp(positions, np.arange(length), out)
    tone = tone[: int(seconds * SAMPLE_RATE)]
    return fade_edges(tone / (np.max(np.abs(tone)) or 1.0), 0.0005, 0.05)
