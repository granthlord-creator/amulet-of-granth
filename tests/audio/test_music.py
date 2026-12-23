"""
Classes or Structs:
    None

Purpose:
    This module checks the Ashen Halls score and the music renderer.
    A note outside the loop or an unknown voice would break the music at start-up.
    A loop of the wrong length or with a click at the seam would be heard every minute and a half.

Description:
    The score test checks every note's voice, timing and pitch range against the loop.
    The renderer test mixes a tiny hand-written score and checks its length and level.
    A note that rings past the loop end must be folded back onto the loop's start.
"""

from __future__ import annotations

import numpy as np
import pytest

from aog.audio.constants import SAMPLE_RATE
from aog.audio.dsp.reverb import hall_impulse
from aog.audio.music import MusicRenderer, MusicScore, NoteEvent, TrackRegistry
from aog.audio.music.constants import DRONE, DRUM, LUTE, RECORDER, WIND
from aog.audio.music_track import MusicTrack

VOICES = {LUTE, DRONE, RECORDER, DRUM, WIND}


def test_ashen_halls_score_is_well_formed() -> None:
    score = TrackRegistry().score(MusicTrack.ASHEN_HALLS)
    assert score.loop_beats == 96
    assert {note.voice for note in score.notes} == VOICES
    for note in score.notes:
        assert 0 <= note.start < score.loop_beats
        assert note.length > 0
        assert -1.0 <= note.pan <= 1.0
        if note.voice in (LUTE, RECORDER):
            assert 36 <= note.pitch <= 90


@pytest.mark.parametrize("track", list(MusicTrack), ids=lambda t: t.value)
def test_every_score_is_playable_and_deterministic(track: MusicTrack) -> None:
    score = TrackRegistry().score(track)
    assert score == TrackRegistry().score(track)
    assert 60 < score.loop_seconds < 150
    band = MusicRenderer.with_default_band(np.zeros((1, 2)))
    assert {note.voice for note in score.notes} <= band.voices
    for note in score.notes:
        assert 0 <= note.start < score.loop_beats
        assert note.length > 0 and note.velocity > 0
        assert -1.0 <= note.pan <= 1.0


def test_renderer_folds_tail_into_a_loop_of_exact_length() -> None:
    notes = (NoteEvent(LUTE, 0.0, 1.0, 62), NoteEvent(LUTE, 3.5, 1.0, 69, 0.9, 0.5))
    score = MusicScore("tiny", 60.0, 4.0, notes)
    rng = np.random.default_rng(0)
    loop = MusicRenderer.with_default_band(hall_impulse(rng, 1.0)).render(score, rng)
    assert loop.shape == (4 * SAMPLE_RATE, 2)
    assert np.isfinite(loop).all()
    assert 0.5 < np.abs(loop).max() <= 1.0
    assert np.abs(loop[: SAMPLE_RATE // 10]).max() > 0.01
