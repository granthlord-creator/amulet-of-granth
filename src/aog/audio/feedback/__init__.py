"""
Classes or Structs:
    None

Purpose:
    This package listens to the game and decides which sounds to play.
    It mirrors the visual feedback classes, so every hit, death and spell is both seen and heard.
    Game systems stay unaware of audio because they only publish events.

Description:
    The feedback classes are Observers that subscribe to the EventBus and return their
    Subscriptions.
    SoundContext places each sound in stereo by where it happened relative to the player.
    The MusicDirector watches the current floor and asks the audio service for its track.
"""

from __future__ import annotations

from aog.audio.feedback.champion_sound_feedback import ChampionSoundFeedback
from aog.audio.feedback.combat_sound_feedback import CombatSoundFeedback
from aog.audio.feedback.crypt_sound_feedback import CryptSoundFeedback
from aog.audio.feedback.floor_music_selector import FloorMusicSelector
from aog.audio.feedback.interface_sound_feedback import InterfaceSoundFeedback
from aog.audio.feedback.item_sound_feedback import ItemSoundFeedback
from aog.audio.feedback.magic_sound_feedback import MagicSoundFeedback
from aog.audio.feedback.music_director import MusicDirector
from aog.audio.feedback.projectile_sound_feedback import ProjectileSoundFeedback
from aog.audio.feedback.queen_sound_feedback import QueenSoundFeedback
from aog.audio.feedback.sound_context import SoundContext
from aog.audio.feedback.status_sound_feedback import StatusSoundFeedback
from aog.audio.feedback.trade_sound_feedback import TradeSoundFeedback

SOUND_FEEDBACK = (
    ChampionSoundFeedback,
    CombatSoundFeedback,
    StatusSoundFeedback,
    ItemSoundFeedback,
    MagicSoundFeedback,
    ProjectileSoundFeedback,
    InterfaceSoundFeedback,
    CryptSoundFeedback,
    QueenSoundFeedback,
    TradeSoundFeedback,
)

__all__ = [
    "ChampionSoundFeedback",
    "CombatSoundFeedback",
    "CryptSoundFeedback",
    "QueenSoundFeedback",
    "FloorMusicSelector",
    "InterfaceSoundFeedback",
    "ItemSoundFeedback",
    "MagicSoundFeedback",
    "MusicDirector",
    "ProjectileSoundFeedback",
    "SOUND_FEEDBACK",
    "SoundContext",
    "StatusSoundFeedback",
    "TradeSoundFeedback",
]
