"""
Classes or Structs:
    None

Purpose:
    This module builds the small textures used by item, status and magic sounds.
    Coins, mail rings, bubbles, paper and bells give each action its own recognizable voice.
    Keeping them apart from impact layers keeps both modules small and focused.

Description:
    Every function takes a numpy Generator, so repeated renders give fresh but repeatable variants.
    Metal textures scatter short inharmonic partial bursts, and bubbles are rising sine chirps.
    The bell function uses classic church bell partial ratios for the fantasy cues.
"""

from __future__ import annotations

import numpy as np

from aog.audio.dsp.envelopes import attack_decay, exp_decay
from aog.audio.dsp.filters import band, highpass, sweep
from aog.audio.dsp.mixing import overlay
from aog.audio.dsp.oscillators import glide, partials, sine, white_noise

BELL_RATIOS = (0.5, 1.0, 1.183, 1.506, 2.0, 2.514, 2.662, 3.011, 4.166)
COIN_RATIOS = (1.0, 2.76, 5.40, 8.93)


def clinks(
    rng: np.random.Generator, count: int, spread: float, low_hz: float, high_hz: float
) -> np.ndarray:
    """Small metal pieces striking stone or each other: coins, buckles, mail."""
    layers = []
    for _ in range(count):
        base = rng.uniform(low_hz, high_hz)
        tau = rng.uniform(0.02, 0.09)
        freqs = [base * r for r in COIN_RATIOS]
        decays = [tau, tau * 0.6, tau * 0.4, tau * 0.3]
        hit = partials(freqs, [1.0, 0.5, 0.3, 0.15], decays, tau * 5)
        layers.append((rng.uniform(0.0, spread), hit * rng.uniform(0.35, 1.0)))
    return overlay(layers)


def chain_jingle(rng: np.random.Generator, seconds: float, density: int) -> np.ndarray:
    """Mail links shaken by a blow: a dense swarm of tiny, bright ticks."""
    layers = []
    for _ in range(density):
        size = rng.uniform(0.004, 0.012)
        tick = sine(rng.uniform(3500, 9000), size) * exp_decay(size, size / 4)
        at = seconds * rng.uniform(0, 1) ** 2
        layers.append((at, tick * rng.uniform(0.2, 1.0) * (1 - at / seconds)))
    return overlay(layers)


def rustle(rng: np.random.Generator, seconds: float, low: float = 1800.0) -> np.ndarray:
    """Paper or cloth: highpassed noise with a crinkly, uneven envelope."""
    noise = highpass(white_noise(rng, seconds), low)
    flutter = np.clip(band(rng.standard_normal(len(noise)), 0.0, 40.0) * 6 + 0.4, 0.0, 1.5)
    return noise * flutter * attack_decay(seconds, seconds * 0.25, seconds * 0.4)


def bubbles(
    rng: np.random.Generator, count: int, spread: float, low_hz: float, high_hz: float
) -> np.ndarray:
    """Liquid: short sine chirps that rise in pitch as each bubble closes."""
    layers = []
    for _ in range(count):
        size = rng.uniform(0.025, 0.07)
        base = rng.uniform(low_hz, high_hz)
        chirp = sine(glide(base, base * rng.uniform(1.6, 2.6), size), size)
        layers.append((rng.uniform(0.0, spread), chirp * attack_decay(size, 0.003, size / 3)))
    return overlay(layers)


def bell(rng: np.random.Generator, hz: float, tau: float, brightness: float = 1.0) -> np.ndarray:
    """A cast bronze bell: the hum, the strike note and its minor-third partial."""
    amps = [0.6, 1.0, 0.7 * brightness, 0.5, 0.45 * brightness, 0.3, 0.25, 0.2, 0.12]
    amps = [a * rng.uniform(0.85, 1.15) for a in amps]
    decays = [tau * 1.6, tau, tau * 0.8, tau * 0.6, tau * 0.5, tau * 0.35, tau * 0.3, 0.2, 0.15]
    return partials([hz * r for r in BELL_RATIOS], amps, decays, tau * 5)


def whoosh(rng: np.random.Generator, seconds: float, low: float, high: float) -> np.ndarray:
    """Air pushed by a swing: a noise band that sweeps up then back down."""
    half = seconds / 2
    rise = sweep(white_noise(rng, half), low, high, 0.9)
    fall = sweep(white_noise(rng, half), high, low * 1.4, 0.9)
    shape = np.concatenate([np.linspace(0, 1, len(rise)) ** 2, np.linspace(1, 0, len(fall)) ** 1.5])
    return np.concatenate([rise, fall]) * shape


def shimmer(
    rng: np.random.Generator, notes_hz: list[float], seconds: float, stagger: float
) -> np.ndarray:
    """Magic sparkle: detuned bell tones that bloom one after another with a tremolo."""
    layers = []
    for index, hz in enumerate(notes_hz):
        tone = sine(hz * rng.uniform(0.997, 1.003), seconds) + 0.35 * sine(hz * 2.01, seconds)
        tremolo = 0.75 + 0.25 * sine(rng.uniform(5.0, 9.0), seconds, rng.uniform(0, 6))
        env = attack_decay(seconds, 0.02, seconds / 3)
        layers.append((index * stagger, tone * tremolo * env))
    return overlay(layers)
