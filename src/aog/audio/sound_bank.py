"""
Classes or Structs:
    SoundBank: Holds the loaded variants of every sound cue and picks one to play.

Purpose:
    This module is the shared store of ready-to-play sound effects.
    Every feedback class plays from the same few hundred Sound objects instead of making copies.
    It never plays the same variant twice in a row, so repeated blows stay lively.

Description:
    SoundBank is a Flyweight store keyed by SoundCue with a list of pygame Sounds per cue.
    The pick method chooses a random variant that differs from the one played last.
    It lives on the main thread and is filled by the AudioService as render jobs finish.
"""

from __future__ import annotations

import random
from typing import Generic, TypeVar

from aog.audio.sound_cue import SoundCue

S = TypeVar("S")


class SoundBank(Generic[S]):
    def __init__(self, rng: random.Random) -> None:
        self._rng = rng
        self._variants: dict[SoundCue, list[S]] = {}
        self._last: dict[SoundCue, int] = {}

    def install(self, cue: SoundCue, sounds: list[S]) -> None:
        self._variants[cue] = list(sounds)

    def __len__(self) -> int:
        return len(self._variants)

    def pick(self, cue: SoundCue) -> S | None:
        sounds = self._variants.get(cue)
        if not sounds:
            return None
        choices = [i for i in range(len(sounds)) if i != self._last.get(cue)] or [0]
        index = self._rng.choice(choices)
        self._last[cue] = index
        return sounds[index]
