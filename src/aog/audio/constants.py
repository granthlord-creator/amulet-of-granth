"""
Classes or Structs:
    None

Purpose:
    This module holds every tuning number of the audio package in one place.
    Volumes, sample rate, channel counts and variant counts are easy to tweak here.
    It also maps biomes to music tracks and sets how often each cue may repeat.

Description:
    The values are plain module constants read by the audio service, recipes and feedback classes.
    SAMPLE_RATE is the rate every sound and track is synthesized at before conversion.
    BRANCH_MUSIC lists each branch's tracks from calm to boss, and other branches use DEFAULT_MUSIC.
"""

from __future__ import annotations

from aog.audio.music_track import MusicTrack
from aog.content.places import TEMPLE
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
    SoundCue.UI_DENIED: 0.3,
}

INTERFACE_CUES = (SoundCue.UI_MOVE, SoundCue.UI_PRESS, SoundCue.UI_BACK, SoundCue.UI_DENIED)

DEFAULT_MUSIC: tuple[MusicTrack, ...] = (
    MusicTrack.ASHEN_HALLS,
    MusicTrack.ASHEN_UNEASE,
    MusicTrack.ASHEN_DREAD,
    MusicTrack.ASHEN_BOSS,
)
BRANCH_MUSIC: dict[str, tuple[MusicTrack, ...]] = {
    "dungeon": DEFAULT_MUSIC,
    "ashen": DEFAULT_MUSIC,
    "crypts": (MusicTrack.CRYPT_PROCESSION, MusicTrack.CRYPT_VIGIL, MusicTrack.CRYPT_HALL),
}
# Places that only a portal leads to.
OUTSIDE_MUSIC: dict[int, MusicTrack] = {TEMPLE: MusicTrack.CRYPT_VIGIL}
