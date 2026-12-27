"""
Classes or Structs:
    RenderedTrack: Frozen result holding one finished music loop.
    RenderMusicJob: Background job that composes and synthesizes one music track.

Purpose:
    This module turns a track name into a ready-to-play stereo loop.
    Rendering a minute and a half of music takes several seconds, so it must not block the game.
    The music fades in by itself as soon as the job is done.

Description:
    RenderMusicJob is a BaseJob that asks the TrackRegistry for the score and the MusicRenderer for
    the mix.
    Its Generator is derived from the audio seed and the track name, so a track always sounds the
    same.
    Cancellation is checked between notes, and a cancelled render returns None.
"""

from __future__ import annotations

import logging
from dataclasses import dataclass

import numpy as np

from aog.audio.constants import SAMPLE_RATE
from aog.audio.dsp.reverb import hall_impulse
from aog.audio.jobs.render_sound_bank_job import numpy_rng
from aog.audio.music.constants import HALL_SECONDS
from aog.audio.music.music_renderer import MusicRenderer, RenderCancelledError
from aog.audio.music.track_registry import TrackRegistry
from aog.audio.music_track import MusicTrack
from aog.concurrency.base_job import BaseJob
from aog.concurrency.cancellation_token import CancellationToken

logger = logging.getLogger(__name__)


@dataclass(frozen=True, slots=True)
class RenderedTrack:
    track: MusicTrack
    loop: np.ndarray


class RenderMusicJob(BaseJob["RenderedTrack | None"]):
    def __init__(self, track: MusicTrack, seed: int) -> None:
        self._track = track
        self._seed = seed

    @staticmethod
    def key_of(track: MusicTrack) -> str:
        return f"render-music-{track.value}"

    @property
    def key(self) -> str:
        return self.key_of(self._track)

    def run(self, token: CancellationToken) -> RenderedTrack | None:
        rng = numpy_rng(self._seed, self.key)
        renderer = MusicRenderer.with_default_band(hall_impulse(rng, HALL_SECONDS))
        try:
            loop = renderer.render(TrackRegistry().score(self._track), rng, token.is_cancelled)
        except RenderCancelledError:
            return None
        loop.setflags(write=False)
        logger.info("rendered music %s (%.1f s)", self._track.value, len(loop) / SAMPLE_RATE)
        return RenderedTrack(self._track, loop)
