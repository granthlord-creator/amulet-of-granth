"""
Classes or Structs:
    None

Purpose:
    This module checks how the sound bank picks variants.
    Playing the same variant twice in a row is exactly the machine-gun effect it must avoid.
    Missing cues must be silently skipped rather than crash the game.

Description:
    The bank is filled with plain strings instead of pygame Sounds, which the generic type allows.
    The tests pick many times and check that no variant repeats back to back.
    An unknown cue returns None.
"""

from __future__ import annotations

import random

from aog.audio.sound_bank import SoundBank
from aog.audio.sound_cue import SoundCue


def test_pick_never_repeats_back_to_back() -> None:
    bank: SoundBank[str] = SoundBank(random.Random(0))
    bank.install(SoundCue.HIT_BLADE, ["a", "b", "c", "d"])
    picks = [bank.pick(SoundCue.HIT_BLADE) for _ in range(200)]
    assert all(x != y for x, y in zip(picks, picks[1:]))
    assert set(picks) == {"a", "b", "c", "d"}


def test_missing_cue_is_silent() -> None:
    bank: SoundBank[str] = SoundBank(random.Random(0))
    assert bank.pick(SoundCue.MISS) is None
