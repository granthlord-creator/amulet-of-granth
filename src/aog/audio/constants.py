"""
Classes or Structs:
    None

Purpose:
    This module holds every tuning number of the audio package in one place.
    Volumes, sample rate, channel counts and variant counts are easy to tweak here.
    It also maps dungeon floors to music tracks and sets how often each cue may repeat.

Description:
    The values are plain module constants read by the audio service, recipes and feedback classes.
    SAMPLE_RATE is the rate every sound and track is synthesized at before conversion.
    FLOOR_MUSIC is keyed by one-based floor number, so floor 1 plays the Ashen Halls theme.
"""

from __future__ import annotations

from aog.audio.music_track import MusicTrack
from aog.audio.sound_cue import SoundCue

SAMPLE_RATE = 44100
MIXER_BUFFER = 512
MIXER_CHANNELS = 32
MUSIC_CHANNELS = 2

AUDIO_SEED = 0x6A47
SOUND_VARIANTS = 4

SFX_VOLUME = 0.75
MUSIC_VOLUME = 0.42
MUSIC_FADE_IN_MS = 4000
MUSIC_FADE_OUT_MS = 2500

PAN_TILES = 9.0
FALLOFF_PER_TILE = 0.07
MIN_DISTANCE_VOLUME = 0.25
CUE_COOLDOWN = 0.035
CUE_COOLDOWNS: dict[SoundCue, float] = {
    SoundCue.NOTICE: 1.5,
    SoundCue.HEAL: 1.2,
    SoundCue.LOOT_DROP: 0.25,
    SoundCue.POISON_TICK: 0.25,
    SoundCue.BLEED_TICK: 0.25,
    SoundCue.REWIND: 0.12,
}

FLOOR_MUSIC: dict[int, MusicTrack] = {1: MusicTrack.ASHEN_HALLS}
