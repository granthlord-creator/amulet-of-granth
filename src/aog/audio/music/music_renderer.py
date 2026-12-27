"""
Classes or Structs:
    RenderCancelledError: Raised when a render is stopped before it finishes.
    MusicRenderer: Mixes a MusicScore into a seamless stereo loop.

Purpose:
    This module turns notes on paper into the finished music of a floor.
    It places every note, adds the hall reverb and masters the level.
    It wraps everything that rings past the loop end back into the start, so the loop never clicks.

Description:
    MusicRenderer is a Builder that collects instrument Strategies by voice name and renders notes
    onto dry and reverb-send buses.
    The send bus is convolved with one hall impulse, then the overflow is folded onto the head.
    It is pure numpy code run by the RenderMusicJob and checks a stop callback between notes.
"""

from __future__ import annotations

from collections.abc import Callable, Mapping

import numpy as np

from aog.audio.constants import SAMPLE_RATE
from aog.audio.dsp.mixing import normalize, pan_mono, place, soft_clip
from aog.audio.dsp.reverb import convolve
from aog.audio.music.constants import (
    BELL,
    CHOIR,
    DRONE,
    DRUM,
    GLASS,
    LUTE,
    MASTER_PEAK,
    ORGAN,
    RECORDER,
    SHIVER,
    STRINGS,
    TAIL_SECONDS,
    WIND,
)
from aog.audio.music.instruments.base_instrument import BaseInstrument
from aog.audio.music.instruments.bowed_glass import BowedGlass
from aog.audio.music.instruments.bowed_strings import BowedStrings
from aog.audio.music.instruments.drone_voice import DroneVoice
from aog.audio.music.instruments.frame_drum import FrameDrum
from aog.audio.music.instruments.funeral_bell import FuneralBell
from aog.audio.music.instruments.ghost_choir import GhostChoir
from aog.audio.music.instruments.pipe_organ import PipeOrgan
from aog.audio.music.instruments.plucked_lute import PluckedLute
from aog.audio.music.instruments.recorder_voice import RecorderVoice
from aog.audio.music.instruments.wind_bed import WindBed
from aog.audio.music.music_score import MusicScore


class RenderCancelledError(Exception):
    """Raised when the stop callback asks a render to give up."""


class MusicRenderer:
    def __init__(self, instruments: Mapping[str, BaseInstrument], hall_ir: np.ndarray) -> None:
        self._instruments = dict(instruments)
        self._hall = hall_ir

    @classmethod
    def with_default_band(cls, hall_ir: np.ndarray) -> MusicRenderer:
        band = {
            LUTE: PluckedLute(),
            DRONE: DroneVoice(),
            RECORDER: RecorderVoice(),
            DRUM: FrameDrum(),
            WIND: WindBed(),
            STRINGS: BowedStrings(gain=0.2, reverb_send=0.3),
            SHIVER: BowedStrings(gain=0.2, reverb_send=0.8, tremolo_hz=10.0),
            CHOIR: GhostChoir(),
            GLASS: BowedGlass(),
            ORGAN: PipeOrgan(),
            BELL: FuneralBell(),
        }
        return cls(band, hall_ir)

    @property
    def voices(self) -> frozenset[str]:
        return frozenset(self._instruments)

    def render(
        self,
        score: MusicScore,
        rng: np.random.Generator,
        should_stop: Callable[[], bool] = lambda: False,
    ) -> np.ndarray:
        """Return a float32 stereo loop exactly score.loop_seconds long."""
        spb = score.seconds_per_beat
        loop_n = int(round(score.loop_seconds * SAMPLE_RATE))
        total = loop_n + int(TAIL_SECONDS * SAMPLE_RATE)
        dry = np.zeros((total, 2))
        send = np.zeros((total, 2))
        for note in score.notes:
            if should_stop():
                raise RenderCancelledError(score.name)
            instrument = self._instruments[note.voice]
            stereo = pan_mono(instrument.render(note, spb, rng), note.pan)
            start = int(round(note.start * spb * SAMPLE_RATE))
            place(dry, stereo, start)
            place(send, stereo * instrument.reverb_send, start)
        mix = convolve(send, self._hall)
        mix[:total] += dry
        loop = self._fold(mix, loop_n)
        return normalize(soft_clip(loop, score.drive), MASTER_PEAK).astype(np.float32)

    @staticmethod
    def _fold(signal: np.ndarray, loop_n: int) -> np.ndarray:
        """Add everything past the loop end back onto the start, as many times as needed."""
        loop = signal[:loop_n].copy()
        for start in range(loop_n, len(signal), loop_n):
            chunk = signal[start : start + loop_n]
            loop[: len(chunk)] += chunk
        return loop
