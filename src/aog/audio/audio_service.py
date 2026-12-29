"""
Classes or Structs:
    AudioService: Plays sound effects and looping music for the whole game.

Purpose:
    This module is the single doorway between the game and the speakers.
    It loads the recordings, starts the background renders and plays cues with pan and volume.
    It cross-fades music between two reserved channels so tracks never cut off abruptly.

Description:
    AudioService is a Facade over pygame's mixer and an injected BaseEffectsPlayer Strategy.
    Render jobs go through the AudioRenderQueue, and update polls it without blocking.
    It is used only on the main thread, which owns the mixer, so it needs no locks.
"""

from __future__ import annotations

import logging
import math
import random
from typing import Any, Generic, TypeVar

import pygame

from aog.audio.constants import (
    AUDIO_SEED,
    CUE_COOLDOWN,
    CUE_COOLDOWNS,
    INTERFACE_CUES,
    MUSIC_CHANNELS,
    MUSIC_FADE_IN_MS,
    MUSIC_FADE_OUT_MS,
    MUSIC_VOLUME,
    SFX_VOLUME,
)
from aog.audio.effects.base_effects_player import BaseEffectsPlayer
from aog.audio.jobs.render_music_job import RenderedTrack, RenderMusicJob
from aog.audio.jobs.render_sound_bank_job import RenderedSounds, RenderSoundBankJob
from aog.audio.music_track import MusicTrack
from aog.audio.pcm_converter import PcmConverter
from aog.audio.recorded_music import RecordedMusic
from aog.audio.recorded_sounds import RecordedSounds
from aog.audio.render_queue import AudioRenderQueue
from aog.audio.sound_bank import SoundBank
from aog.audio.sound_cue import SoundCue
from aog.concurrency.base_job import BaseJob
from aog.concurrency.task_runner import TaskRunner

logger = logging.getLogger(__name__)

S = TypeVar("S")


class AudioService(Generic[S]):
    def __init__(
        self,
        runner: TaskRunner,
        converter: PcmConverter,
        rng: random.Random,
        effects: BaseEffectsPlayer[S],
    ) -> None:
        self._converter = converter
        self._effects = effects
        self._bank: SoundBank[S] = SoundBank(rng)
        self._music: dict[MusicTrack, pygame.mixer.Sound] = {}
        self._recordings = RecordedSounds()
        self._recorded_music = RecordedMusic()
        self._renders = AudioRenderQueue(
            runner,
            self._sound_jobs(self._recordings.cues),
            self._music_jobs(self._recorded_music.tracks),
        )
        self._channels = [pygame.mixer.Channel(i) for i in range(MUSIC_CHANNELS)]
        self._active = 0
        self._wanted: MusicTrack | None = None
        self._playing: MusicTrack | None = None
        self._clock = 0.0
        self._music_volume = self._effects_volume = self._button_volume = 1.0
        self._last_played: dict[SoundCue, float] = {}

    @staticmethod
    def _sound_jobs(recorded: frozenset[SoundCue]) -> list[BaseJob[Any]]:
        """Menu clicks come first, because the title screen needs them at once."""
        interface = [cue for cue in INTERFACE_CUES if cue not in recorded]
        others = [cue for cue in SoundCue if cue not in recorded.union(INTERFACE_CUES)]
        return [RenderSoundBankJob(AUDIO_SEED, cues) for cues in (interface, others) if cues]

    @staticmethod
    def _music_jobs(recorded: frozenset[MusicTrack]) -> list[BaseJob[Any]]:
        return [RenderMusicJob(track, AUDIO_SEED) for track in MusicTrack if track not in recorded]

    def play(self, cue: SoundCue, volume: float = 1.0, pan: float = 0.0) -> None:
        cooldown = CUE_COOLDOWNS.get(cue, CUE_COOLDOWN)
        if self._clock - self._last_played.get(cue, -10.0) < cooldown:
            return
        sound = self._bank.pick(cue)
        if sound is None:
            return
        angle = (max(-1.0, min(1.0, pan)) + 1.0) * math.pi / 4.0
        gain = max(0.0, min(1.0, volume * SFX_VOLUME * self._level(cue)))
        left, right = math.cos(angle) * math.sqrt(2), math.sin(angle) * math.sqrt(2)
        if self._effects.play(sound, min(1.0, gain * left), min(1.0, gain * right)):
            self._last_played[cue] = self._clock

    def _level(self, cue: SoundCue) -> float:
        return self._button_volume if cue in INTERFACE_CUES else self._effects_volume

    def set_volumes(self, music: float, effects: float, buttons: float) -> None:
        """The player's own volumes from 0 to 1; running music follows at once."""
        self._music_volume, self._effects_volume = music, effects
        self._button_volume = buttons
        self._channels[self._active].set_volume(MUSIC_VOLUME * music)

    def play_music(self, track: MusicTrack | None) -> None:
        self._wanted = track
        if track is not None and track not in self._music:
            recording = self._recorded_music.load(track)
            if recording is not None:
                self._music[track] = recording
            else:
                self._renders.prioritize(RenderMusicJob.key_of(track))
        self._sync_music()

    def update(self, dt: float) -> None:
        self._clock += dt
        recorded = self._recordings.next_files()
        if recorded is not None:
            cue, paths = recorded
            self._bank.install(cue, [self._effects.load(path) for path in paths])
        self._collect(self._renders.poll())

    def shutdown(self) -> None:
        self._renders.cancel()
        self._effects.stop()
        pygame.mixer.stop()

    def _collect(self, rendered: RenderedSounds | RenderedTrack | None) -> None:
        if isinstance(rendered, RenderedSounds):
            for cue, clips in rendered.clips.items():
                self._bank.install(cue, [self._effects.convert(clip) for clip in clips])
            logger.info("installed %d sound cues", len(self._bank))
        elif isinstance(rendered, RenderedTrack):
            self._music[rendered.track] = self._converter.to_sound(rendered.loop)
            self._sync_music()

    def _sync_music(self) -> None:
        if self._wanted is self._playing:
            return
        if self._wanted is not None and self._wanted not in self._music:
            return  # Keep the old music until the new track is rendered.
        self._channels[self._active].fadeout(MUSIC_FADE_OUT_MS)
        self._playing = self._wanted
        if self._wanted is None:
            return
        self._active = (self._active + 1) % len(self._channels)
        channel = self._channels[self._active]
        channel.set_volume(MUSIC_VOLUME * self._music_volume)
        channel.play(self._music[self._wanted], loops=-1, fade_ms=MUSIC_FADE_IN_MS)
