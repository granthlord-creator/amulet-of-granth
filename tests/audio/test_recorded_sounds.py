"""
Classes or Structs:
    None: Tests for the recorded sound effects.

Purpose:
    These tests keep the recordings and the sound cues in step.
    A misspelled file would otherwise stay silent without anyone noticing.
    The credits must ship together with the recordings.

Description:
    The real data folder is checked, and loading runs on a dummy speaker.
    A temporary folder shows what happens without recordings.
    Nothing is ever played aloud.
"""

from __future__ import annotations

import pygame
import pytest

from aog.audio.recorded_sounds import SOUNDS_DIR, RecordedSounds
from aog.audio.sound_cue import SoundCue


@pytest.fixture
def mixer(monkeypatch):
    monkeypatch.setenv("SDL_AUDIODRIVER", "dummy")
    pygame.mixer.init()
    yield
    pygame.mixer.quit()


def test_every_file_belongs_to_a_cue() -> None:
    names = {path.stem.rsplit("_", 1)[0] for path in SOUNDS_DIR.glob("*.ogg")}
    assert names and names == {cue.value for cue in RecordedSounds().cues}
    assert (SOUNDS_DIR / "CREDITS.md").exists()


def test_every_recording_loads_once(mixer) -> None:
    recordings, loaded = RecordedSounds(), {}
    while (fresh := recordings.next_files()) is not None:
        cue, paths = fresh
        assert cue not in loaded
        loaded[cue] = [pygame.mixer.Sound(path) for path in paths]
    assert set(loaded) == recordings.cues
    for takes in loaded.values():
        assert len(takes) >= 2 and all(0.05 < take.get_length() < 8 for take in takes)


def test_an_empty_folder_leaves_everything_to_the_recipes(tmp_path) -> None:
    recordings = RecordedSounds(tmp_path)
    assert not recordings.cues and recordings.next_files() is None
    assert SoundCue.HIT_BLADE not in recordings.cues
