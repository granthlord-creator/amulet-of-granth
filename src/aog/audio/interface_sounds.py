"""
Classes or Structs:
    InterfaceSounds: The small set of sounds that menus and buttons may play.

Purpose:
    This module gives every menu, button and panel the same light click feedback.
    Screens say what the player did, such as moving or going back, and never name a cue.
    It also lets a screen tell whether something already answered the current click.

Description:
    InterfaceSounds is a Facade over AudioProtocol with one method per kind of interaction.
    The count grows with every sound, so an observer can avoid a second sound for one event.
    It is shared through AppServices and used on the main thread only.
"""

from __future__ import annotations

from aog.audio.audio_protocol import AudioProtocol
from aog.audio.sound_cue import SoundCue


class InterfaceSounds:
    def __init__(self, audio: AudioProtocol) -> None:
        self._audio = audio
        self.count = 0

    def move(self) -> None:
        """The highlight moved to another choice."""
        self._play(SoundCue.UI_MOVE)

    def press(self) -> None:
        """A button was pressed or a panel opened."""
        self._play(SoundCue.UI_PRESS)

    def back(self) -> None:
        """A panel closed or a choice was cancelled."""
        self._play(SoundCue.UI_BACK)

    def deny(self) -> None:
        """The game refused what the player asked for."""
        self._play(SoundCue.UI_DENIED)

    def _play(self, cue: SoundCue) -> None:
        self.count += 1
        self._audio.play(cue)
