"""
Classes or Structs:
    None

Purpose:
    This module builds the physical layers that make a weapon blow feel heavy and real.
    A believable hit is a sharp transient, a body thump, a material texture and sometimes a ring.
    Recipes stack these layers in different amounts to get blades, maces, axes and bites.

Description:
    Every function takes a numpy Generator and returns a layer normalized to a peak of one.
    Thumps are falling sines with low noise, cracks are clusters of tiny clicks, and slices are
    band-limited noise bursts.
    Rings use inharmonic partials so steel sounds like steel and bone sounds hollow.
"""

from __future__ import annotations

import numpy as np

from aog.audio.dsp.envelopes import attack_decay, exp_decay
from aog.audio.dsp.filters import band, lowpass
from aog.audio.dsp.mixing import normalize, overlay
from aog.audio.dsp.oscillators import glide, partials, sine, white_noise

STEEL_RATIOS = (1.0, 1.52, 2.31, 2.97, 3.83, 4.71)
BONE_RATIOS = (1.0, 1.63, 2.58, 3.9)


def click(rng: np.random.Generator, low: float = 2200.0, seconds: float = 0.006) -> np.ndarray:
    """The instant of contact: a hard, bright transient."""
    noise = band(white_noise(rng, seconds), low, 12000.0) * exp_decay(seconds, 0.0015)
    return normalize(noise, 1.0)


def thump(
    rng: np.random.Generator, start_hz: float, end_hz: float, seconds: float, tau: float
) -> np.ndarray:
    """The body taking the blow: a falling low sine with a breath of low noise."""
    jitter = rng.uniform(0.92, 1.08)
    tone = sine(glide(start_hz * jitter, end_hz * jitter, seconds, 0.45), seconds)
    tone *= exp_decay(seconds, tau)
    rumble = normalize(lowpass(white_noise(rng, seconds), 260.0), 1.0)
    rumble *= exp_decay(seconds, tau * 0.7)
    return normalize(tone + rumble * 0.5, 1.0)


def slice_noise(
    rng: np.random.Generator, seconds: float, low: float, high: float, tau: float
) -> np.ndarray:
    """Edge through flesh or cloth: a short, bright band of noise."""
    noise = band(white_noise(rng, seconds), low, high) * attack_decay(seconds, 0.0015, tau)
    return normalize(noise, 1.0)


def crack(
    rng: np.random.Generator, count: int, spread: float, low: float = 1200.0, high: float = 6500.0
) -> np.ndarray:
    """A crunch made of many tiny clicks: breaking bone, splintering wood."""
    layers = []
    for _ in range(count):
        size = rng.uniform(0.0015, 0.005)
        grain = white_noise(rng, size) * exp_decay(size, size / 3) * rng.uniform(0.3, 1.0)
        layers.append((rng.uniform(0.0, spread) ** 1.6 / spread**0.6, grain))
    return normalize(band(overlay(layers), low, high), 1.0)


def squelch(rng: np.random.Generator, seconds: float, high: float = 1800.0) -> np.ndarray:
    """Wet gore: low noise chopped by a fast, jittery tremolo."""
    noise = lowpass(white_noise(rng, seconds), high)
    wobble = np.abs(sine(rng.uniform(22.0, 40.0), seconds, rng.uniform(0, 6))) ** 2
    grit = np.clip(rng.standard_normal(len(noise)) * 0.5 + 0.6, 0.0, 1.0)
    return normalize(noise * wobble * grit * attack_decay(seconds, 0.006, seconds / 3), 1.0)


def tear(rng: np.random.Generator, seconds: float, grains: int) -> np.ndarray:
    """Teeth and claws ripping: a burst of uneven noise grains."""
    layers = []
    for index in range(grains):
        size = rng.uniform(0.008, 0.03)
        piece = band(white_noise(rng, size), rng.uniform(600, 1400), rng.uniform(2500, 5500))
        fade = 1.0 - index / grains
        piece = piece * attack_decay(size, 0.002, size / 3) * fade
        layers.append((seconds * index / grains, piece))
    return normalize(overlay(layers), 1.0)


def ring(
    rng: np.random.Generator, base_hz: float, tau: float, ratios: tuple[float, ...] = STEEL_RATIOS
) -> np.ndarray:
    """A struck body ringing out: steel by default, or bone with BONE_RATIOS."""
    seconds = tau * 5.0
    freqs = [base_hz * r * rng.uniform(0.985, 1.015) for r in ratios]
    amps = [rng.uniform(0.4, 1.0) / (i + 1) ** 0.5 for i in range(len(ratios))]
    decays = [tau / (1.0 + i * 0.35) for i in range(len(ratios))]
    return normalize(partials(freqs, amps, decays, seconds), 1.0)
