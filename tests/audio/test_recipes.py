"""
Classes or Structs:
    None

Purpose:
    This module checks that every sound effect recipe renders a usable clip.
    A broken recipe would only show up as silence or a crash when a cue first plays.
    Rendering each cue once here catches that before the game runs.

Description:
    The tests build the room and hall impulses once and render one variant per SoundCue.
    Each clip must be stereo float32, finite, non-silent, read-only and within full scale.
    Re-rendering with the same seed must give identical samples, which keeps audio repeatable.
"""

from __future__ import annotations

import numpy as np
import pytest

from aog.audio.dsp.reverb import hall_impulse, room_impulse
from aog.audio.recipes import RecipeRegistry, Space
from aog.audio.sound_cue import SoundCue


@pytest.fixture(scope="module")
def spaces() -> dict[Space, np.ndarray]:
    rng = np.random.default_rng(0)
    return {Space.ROOM: room_impulse(rng), Space.HALL: hall_impulse(rng, 2.0)}


@pytest.mark.parametrize("cue", list(SoundCue), ids=lambda c: c.value)
def test_every_cue_renders_a_clean_clip(cue: SoundCue, spaces: dict[Space, np.ndarray]) -> None:
    clip = RecipeRegistry().recipe(cue).render(np.random.default_rng(1), spaces)
    assert clip.dtype == np.float32
    assert clip.ndim == 2 and clip.shape[1] == 2
    assert np.isfinite(clip).all()
    assert 0.05 < np.abs(clip).max() <= 1.0
    assert not clip.flags.writeable


def test_renders_are_repeatable(spaces: dict[Space, np.ndarray]) -> None:
    recipe = RecipeRegistry().recipe(SoundCue.HIT_BLADE)
    first = recipe.render(np.random.default_rng(7), spaces)
    second = recipe.render(np.random.default_rng(7), spaces)
    assert np.array_equal(first, second)
