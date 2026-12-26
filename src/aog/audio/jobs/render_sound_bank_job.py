"""
Classes or Structs:
    RenderedSounds: Frozen result holding every variant clip of every sound cue.
    RenderSoundBankJob: Background job that synthesizes a group of sound effects.

Purpose:
    This module creates the sound effects that have no recording when the game starts, menus first.
    Synthesizing them in code keeps magic and menus free to change with one line.
    Several variants per cue stop repeated hits from sounding like a machine gun.

Description:
    RenderSoundBankJob is a BaseJob that builds the room and hall impulse responses once and asks
    the RecipeRegistry for each cue's recipe.
    Every variant gets its own Generator derived from the audio seed, so renders are repeatable.
    It checks the CancellationToken between cues and returns read-only float32 arrays.
"""

from __future__ import annotations

import logging
from collections.abc import Iterable
from dataclasses import dataclass

import numpy as np

from aog.audio.constants import SOUND_VARIANTS
from aog.audio.dsp.reverb import hall_impulse, room_impulse
from aog.audio.recipes.base_sound_recipe import Space
from aog.audio.recipes.recipe_registry import RecipeRegistry
from aog.audio.sound_cue import SoundCue
from aog.concurrency.base_job import BaseJob
from aog.concurrency.cancellation_token import CancellationToken
from aog.concurrency.seeded_rng import derive_rng

logger = logging.getLogger(__name__)


def numpy_rng(seed: int, key: str) -> np.random.Generator:
    return np.random.default_rng(derive_rng(seed, key).getrandbits(64))


@dataclass(frozen=True, slots=True)
class RenderedSounds:
    clips: dict[SoundCue, tuple[np.ndarray, ...]]


class RenderSoundBankJob(BaseJob[RenderedSounds]):
    def __init__(
        self, seed: int, cues: Iterable[SoundCue] = SoundCue, variants: int = SOUND_VARIANTS
    ) -> None:
        self._cues = tuple(cues)
        self._seed = seed
        self._variants = variants

    @property
    def key(self) -> str:
        return f"render-sound-bank-{len(self._cues)}"

    def run(self, token: CancellationToken) -> RenderedSounds:
        spaces = {
            Space.ROOM: room_impulse(numpy_rng(self._seed, "room")),
            Space.HALL: hall_impulse(numpy_rng(self._seed, "hall"), 3.0),
        }
        registry = RecipeRegistry()
        clips: dict[SoundCue, tuple[np.ndarray, ...]] = {}
        for cue in self._cues:
            if token.is_cancelled():
                break
            recipe = registry.recipe(cue)
            clips[cue] = tuple(
                recipe.render(numpy_rng(self._seed, f"{cue.value}:{v}"), spaces)
                for v in range(self._variants)
            )
        logger.info("rendered %d sound cues", len(clips))
        return RenderedSounds(clips)
