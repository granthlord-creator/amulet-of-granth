"""
Classes or Structs:
    AudioService: Plays sound effects and looping music through pygame's mixer.

Purpose:
    This module is the single doorway between the game and the speakers.
    It starts the background renders, installs their results and plays cues with pan and volume.
    It cross-fades music between two reserved channels so tracks never cut off abruptly.

Description:
    AudioService is a Facade over pygame.mixer that implements AudioProtocol.
    Render jobs run on the TaskRunner, and update polls their TaskHandles without blocking.
    It is used only on the main thread, which owns the mixer, so it needs no locks.
"""

from __future__ import annotations

import logging
import math
import random

import pygame

from aog.audio.constants import (
    AUDIO_SEED,
    CUE_COOLDOWN,
    CUE_COOLDOWNS,
    MUSIC_CHANNELS,
    MUSIC_FADE_IN_MS,
    MUSIC_FADE_OUT_MS,
    MUSIC_VOLUME,
    SFX_VOLUME,
)
from aog.audio.jobs.render_music_job import RenderedTrack, RenderMusicJob
from aog.audio.jobs.render_sound_bank_job import RenderedSounds, RenderSoundBankJob
from aog.audio.music_track import MusicTrack
from aog.audio.pcm_converter import PcmConverter
from aog.audio.sound_bank import SoundBank
from aog.audio.sound_cue import SoundCue
from aog.concurrency.task_handle import TaskHandle
from aog.concurrency.task_runner import TaskRunner

logger = logging.getLogger(__name__)


class AudioService:
    def __init__(self, runner: TaskRunner, converter: PcmConverter, rng: random.Random) -> None:
        self._converter = converter
        self._bank: SoundBank[pygame.mixer.Sound] = SoundBank(rng)
        self._music: dict[MusicTrack, pygame.mixer.Sound] = {}
        self._sound_job: TaskHandle[RenderedSounds] | None = runner.submit(
            RenderSoundBankJob(AUDIO_SEED)
        )
        self._music_jobs: dict[MusicTrack, TaskHandle[RenderedTrack | None]] = {
            track: runner.submit(RenderMusicJob(track, AUDIO_SEED)) for track in MusicTrack
        }
        self._channels = [pygame.mixer.Channel(i) for i in range(MUSIC_CHANNELS)]
        self._active = 0
        self._wanted: MusicTrack | None = None
        self._playing: MusicTrack | None = None
        self._clock = 0.0
        self._last_played: dict[SoundCue, float] = {}

    def play(self, cue: SoundCue, volume: float = 1.0, pan: float = 0.0) -> None:
        cooldown = CUE_COOLDOWNS.get(cue, CUE_COOLDOWN)
        if self._clock - self._last_played.get(cue, -10.0) < cooldown:
            return
        sound = self._bank.pick(cue)
        if sound is None:
            return
        channel = sound.play()
        if channel is None:
            return
        self._last_played[cue] = self._clock
        angle = (max(-1.0, min(1.0, pan)) + 1.0) * math.pi / 4.0
        gain = max(0.0, min(1.0, volume * SFX_VOLUME))
        left, right = math.cos(angle) * math.sqrt(2), math.sin(angle) * math.sqrt(2)
        channel.set_volume(min(1.0, gain * left), min(1.0, gain * right))

    def play_music(self, track: MusicTrack | None) -> None:
        self._wanted = track
        self._sync_music()

    def update(self, dt: float) -> None:
        self._clock += dt
        self._collect_sounds()
        self._collect_music()

    def shutdown(self) -> None:
        if self._sound_job is not None:
            self._sound_job.cancel()
        for handle in self._music_jobs.values():
            handle.cancel()
        pygame.mixer.stop()

    def _collect_sounds(self) -> None:
        job = self._sound_job
        if job is None or not job.is_done():
            return
        self._sound_job = None
        try:
            rendered = job.result()
        except Exception:
            logger.exception("sound effects failed to render")
            return
        for cue, clips in rendered.clips.items():
            self._bank.install(cue, [self._converter.to_sound(clip) for clip in clips])
        logger.info("installed %d sound cues", len(self._bank))

    def _collect_music(self) -> None:
        for track, job in list(self._music_jobs.items()):
            if not job.is_done():
                continue
            del self._music_jobs[track]
            try:
                rendered = job.result()
            except Exception:
                logger.exception("music %s failed to render", track.value)
                continue
            if rendered is not None:
                self._music[track] = self._converter.to_sound(rendered.loop)
                self._sync_music()

    def _sync_music(self) -> None:
        if self._wanted is self._playing:
            return
        if self._wanted is not None and self._wanted not in self._music:
            if self._playing is not None:
                self._channels[self._active].fadeout(MUSIC_FADE_OUT_MS)
                self._playing = None
            return
        self._channels[self._active].fadeout(MUSIC_FADE_OUT_MS)
        self._playing = self._wanted
        if self._wanted is None:
            return
        self._active = (self._active + 1) % len(self._channels)
        channel = self._channels[self._active]
        channel.set_volume(MUSIC_VOLUME)
        channel.play(self._music[self._wanted], loops=-1, fade_ms=MUSIC_FADE_IN_MS)
