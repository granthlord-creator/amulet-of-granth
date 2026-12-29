"""
Classes or Structs:
    None

Purpose:
    This module checks that finished music files are found and used.
    The web version depends on them, because composing in a browser takes minutes.
    Desktop builds have no such files and must keep composing.

Description:
    The tests put a short recording into a temporary folder under a track's name.
    They check RecordedMusic and the list of render jobs AudioService derives from it.
    The dummy audio driver keeps them silent.
"""

from __future__ import annotations

import os
import shutil

os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame  # noqa: E402

from aog.audio.audio_service import AudioService  # noqa: E402
from aog.audio.jobs.render_music_job import RenderMusicJob  # noqa: E402
from aog.audio.music_track import MusicTrack  # noqa: E402
from aog.audio.recorded_music import RecordedMusic  # noqa: E402
from aog.audio.recorded_sounds import SOUNDS_DIR  # noqa: E402


def test_a_finished_track_is_loaded_and_not_composed_again(tmp_path):
    shutil.copy(next(SOUNDS_DIR.glob("*.ogg")), tmp_path / "ashen_halls.ogg")
    music = RecordedMusic(tmp_path)
    assert music.tracks == {MusicTrack.ASHEN_HALLS}
    pygame.mixer.init()
    assert music.load(MusicTrack.ASHEN_HALLS).get_length() > 0
    assert music.load(MusicTrack.ASHEN_BOSS) is None
    keys = [job.key for job in AudioService._music_jobs(music.tracks)]
    assert RenderMusicJob.key_of(MusicTrack.ASHEN_HALLS) not in keys
    assert len(keys) == len(MusicTrack) - 1


def test_without_files_every_track_is_composed(tmp_path):
    assert not RecordedMusic(tmp_path / "missing").tracks
    assert len(AudioService._music_jobs(frozenset())) == len(MusicTrack)
