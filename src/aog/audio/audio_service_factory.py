"""
Classes or Structs:
    AudioServiceFactory: Opens the mixer and builds the right audio service for this launch.

Purpose:
    This module decides at start-up whether the game will have sound.
    A missing sound device or a smoke test gets the silent service instead of a crash.
    It also sets the mixer up the way the synthesized audio expects.

Description:
    AudioServiceFactory is a Factory whose configure_mixer runs before pygame.init and whose create
    returns an AudioService or a NullAudioService.
    It reserves the music channels so sound effects can never steal them.
    It runs on the main thread, which owns the mixer.
"""

from __future__ import annotations

import logging
import random

import pygame

from aog.audio.audio_protocol import AudioProtocol
from aog.audio.audio_service import AudioService
from aog.audio.constants import MIXER_BUFFER, MIXER_CHANNELS, MUSIC_CHANNELS, SAMPLE_RATE
from aog.audio.effects.base_effects_player import BaseEffectsPlayer
from aog.audio.effects.mixer_effects_player import MixerEffectsPlayer
from aog.audio.null_audio_service import NullAudioService
from aog.audio.pcm_converter import PcmConverter
from aog.concurrency.task_runner import TaskRunner

logger = logging.getLogger(__name__)


class AudioServiceFactory:
    @staticmethod
    def configure_mixer(buffer: int = MIXER_BUFFER) -> None:
        pygame.mixer.pre_init(SAMPLE_RATE, -16, 2, buffer)

    @staticmethod
    def create(
        runner: TaskRunner, enabled: bool, effects: BaseEffectsPlayer | None = None
    ) -> AudioProtocol:
        """Effects go through the mixer like the music, unless another player is given."""
        if not enabled:
            return NullAudioService()
        try:
            if pygame.mixer.get_init() is None:
                pygame.mixer.init(SAMPLE_RATE, -16, 2, MIXER_BUFFER)
        except pygame.error as error:
            logger.warning("no audio device, playing silently: %s", error)
            return NullAudioService()
        pygame.mixer.set_num_channels(MIXER_CHANNELS)
        pygame.mixer.set_reserved(MUSIC_CHANNELS)
        logger.info("mixer open: %s", pygame.mixer.get_init())
        converter = PcmConverter.from_mixer()
        return AudioService(
            runner, converter, random.Random(), effects or MixerEffectsPlayer(converter)
        )
