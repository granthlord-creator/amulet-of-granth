"""
Classes or Structs:
    AudioBaker: Renders the synthesized music and sounds to ogg files for the web version.

Purpose:
    This module composes the music on the developer's computer instead of in the player's browser.
    A browser would need minutes for it, and the page would freeze meanwhile.
    The files are kept between builds and only made again when the audio code changes.

Description:
    AudioBaker runs the game's own render jobs in a ProcessPoolExecutor, one track per process.
    Files get the names RecordedMusic and RecordedSounds look for, so the game needs no extra code.
    The cache folder is named after a hash of the audio package.
"""

from __future__ import annotations

import hashlib
import shutil
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import soundfile

from aog.audio.constants import AUDIO_SEED, SAMPLE_RATE
from aog.audio.jobs.render_music_job import RenderMusicJob
from aog.audio.jobs.render_sound_bank_job import RenderSoundBankJob
from aog.audio.music_track import MusicTrack
from aog.audio.recorded_sounds import RecordedSounds
from aog.audio.sound_cue import SoundCue
from aog.concurrency.cancellation_token import CancellationToken

# The ogg encoder can crash on one huge write, so long tracks are written in pieces.
BLOCK = 65536


def write_ogg(path: Path, clip: np.ndarray) -> None:
    channels = 1 if clip.ndim == 1 else clip.shape[1]
    with soundfile.SoundFile(
        path, "w", samplerate=SAMPLE_RATE, channels=channels, format="OGG", subtype="VORBIS"
    ) as file:
        for start in range(0, len(clip), BLOCK):
            file.write(np.clip(clip[start : start + BLOCK], -1.0, 1.0))


def bake_track(track: MusicTrack, folder: Path) -> None:
    rendered = RenderMusicJob(track, AUDIO_SEED).run(CancellationToken())
    assert rendered is not None
    write_ogg(folder / f"{track.value}.ogg", rendered.loop)


def bake_sounds(folder: Path) -> None:
    recorded = RecordedSounds().cues
    cues = [cue for cue in SoundCue if cue not in recorded]
    rendered = RenderSoundBankJob(AUDIO_SEED, cues).run(CancellationToken())
    for cue, clips in rendered.clips.items():
        for take, clip in enumerate(clips, start=1):
            write_ogg(folder / f"{cue.value}_{take}.ogg", clip)


class AudioBaker:
    def __init__(self, package: Path, cache: Path) -> None:
        self._package = package
        self._cache = cache

    def bake(self) -> Path:
        """The folder with music and sounds, rendered now unless nothing changed."""
        target = self._cache / f"audio-{self._fingerprint()}"
        if target.is_dir():
            return target
        for old in self._cache.glob("audio-*"):
            shutil.rmtree(old)
        partial = self._cache / "audio-partial"
        music, sounds = partial / "music", partial / "sounds"
        music.mkdir(parents=True)
        sounds.mkdir()
        with ProcessPoolExecutor() as pool:
            jobs = [pool.submit(bake_track, track, music) for track in MusicTrack]
            jobs.append(pool.submit(bake_sounds, sounds))
            for job in jobs:
                job.result()
        return partial.rename(target)

    def _fingerprint(self) -> str:
        digest = hashlib.sha256()
        recordings = (self._package / "data" / "sounds").glob("*.ogg")
        for path in sorted((self._package / "audio").rglob("*.py")):
            digest.update(path.read_bytes())
        for path in sorted(recordings):
            digest.update(path.name.encode())
        return digest.hexdigest()[:16]
