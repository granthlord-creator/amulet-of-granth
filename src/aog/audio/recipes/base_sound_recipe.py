"""
Classes or Structs:
    Space: The acoustic space a sound is placed in, a stone room or a vast hall.
    BaseSoundRecipe: Abstract Strategy that turns random numbers into one finished sound clip.

Purpose:
    This module gives every sound recipe the same finishing chain.
    Recipes only describe their layers, while loudness, reverb and variation stay consistent.
    That consistency is what makes all the sounds feel like one game.

Description:
    BaseSoundRecipe uses the Template Method pattern: render calls the abstract compose step,
    then saturates, adds reverb, repitches and normalizes.
    The impulse responses for each Space are built once per job and passed in.
    It is pure numpy code and runs on a worker thread with its own seeded Generator.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from collections.abc import Mapping
from enum import Enum

import numpy as np

from aog.audio.dsp.mixing import finish, normalize, pan_mono, repitch, soft_clip
from aog.audio.dsp.reverb import add_reverb


class Space(Enum):
    ROOM = "room"
    HALL = "hall"


class BaseSoundRecipe(ABC):
    def __init__(
        self,
        level: float = 0.9,
        wet: float = 0.14,
        space: Space = Space.ROOM,
        drive: float = 0.0,
        pitch_jitter: float = 0.05,
    ) -> None:
        self.level = level
        self.wet = wet
        self.space = space
        self.drive = drive
        self.pitch_jitter = pitch_jitter

    @abstractmethod
    def compose(self, rng: np.random.Generator) -> np.ndarray:
        """Build the dry mono or stereo signal for one variant."""

    def render(self, rng: np.random.Generator, spaces: Mapping[Space, np.ndarray]) -> np.ndarray:
        dry = self.compose(rng)
        if self.drive > 0:
            dry = soft_clip(dry, self.drive)
        stereo = dry if dry.ndim == 2 else pan_mono(dry, 0.0)
        wet = add_reverb(stereo, spaces[self.space], self.wet) if self.wet > 0 else stereo
        ratio = 2.0 ** rng.uniform(-self.pitch_jitter, self.pitch_jitter)
        return finish(normalize(repitch(wet, ratio), self.level))
