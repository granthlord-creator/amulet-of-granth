"""
Classes or Structs:
    None

Purpose:
    This package holds the different ways a sound effect can reach the speakers.
    The desktop and the web page need different ways to answer a blow without a delay.
    The rest of the audio package never needs to know which one is in use.

Description:
    BaseEffectsPlayer is the Strategy interface that the AudioService plays every effect through.
    MixerEffectsPlayer uses pygame's mixer, and WebEffectsPlayer uses the browser's own audio.
    Music does not go through this package.
"""

from __future__ import annotations

from aog.audio.effects.base_effects_player import BaseEffectsPlayer
from aog.audio.effects.mixer_effects_player import MixerEffectsPlayer
from aog.audio.effects.web_effects_player import WebEffectsPlayer

__all__ = ["BaseEffectsPlayer", "MixerEffectsPlayer", "WebEffectsPlayer"]
