"""
Classes or Structs:
    FakeBrowser: Stands in for the page's effects.js and writes down every call.
    IdleExecutor: Accepts render jobs but never runs them.

Purpose:
    This module checks that sound effects reach the player that was chosen for them.
    The web version must not send effects through the slow mixer again.
    The desktop version must keep using the mixer.

Description:
    An AudioService runs on the dummy audio driver with one of the two effects players.
    The fake browser shows what the web page would be asked to play.
    Nothing is ever played aloud.
"""

from __future__ import annotations

from concurrent.futures import Executor, Future

import numpy as np
import pygame
import pytest

from aog.audio.audio_service import AudioService
from aog.audio.audio_service_factory import AudioServiceFactory
from aog.audio.constants import SAMPLE_RATE, SFX_VOLUME
from aog.audio.effects import MixerEffectsPlayer, WebEffectsPlayer
from aog.audio.pcm_converter import PcmConverter
from aog.audio.sound_cue import SoundCue
from aog.concurrency.task_runner import TaskRunner


class FakeBrowser:
    def __init__(self) -> None:
        self.loaded: list[str] = []
        self.added: list[tuple[np.ndarray, int]] = []
        self.played: list[tuple[int, float, float]] = []
        self.ready = True
        self.stopped = False

    def load(self, path: str) -> int:
        self.loaded.append(path)
        return len(self.loaded) - 1

    def add(self, samples: np.ndarray, rate: int) -> int:
        self.added.append((samples, rate))
        return 1000 + len(self.added)

    def play(self, sound: int, left: float, right: float) -> bool:
        if self.ready:
            self.played.append((sound, left, right))
        return self.ready

    def stop(self) -> None:
        self.stopped = True


class IdleExecutor(Executor):
    """Never runs a job, so no test waits for a render."""

    def submit(self, fn, /, *args, **kwargs) -> Future:
        return Future()


@pytest.fixture
def runner(monkeypatch):
    monkeypatch.setenv("SDL_AUDIODRIVER", "dummy")
    pygame.mixer.init()
    yield TaskRunner(executor=IdleExecutor())
    pygame.mixer.quit()


def loaded_service(runner: TaskRunner, browser: FakeBrowser) -> AudioService:
    service = AudioServiceFactory.create(runner, True, WebEffectsPlayer(browser))
    for _ in SoundCue:
        service.update(0.1)
    return service


def test_web_effects_skip_the_mixer(runner) -> None:
    browser = FakeBrowser()
    service = loaded_service(runner, browser)
    service.play(SoundCue.HIT_BLADE)
    [(sound, left, right)] = browser.played
    assert "hit_blade_" in browser.loaded[sound]
    assert left == pytest.approx(SFX_VOLUME) and right == pytest.approx(SFX_VOLUME)
    assert not pygame.mixer.get_busy()
    service.shutdown()
    assert browser.stopped


def test_web_effects_keep_panning_and_cooldown(runner) -> None:
    browser = FakeBrowser()
    service = loaded_service(runner, browser)
    service.play(SoundCue.HIT_BLADE, pan=-1.0)
    service.play(SoundCue.HIT_BLADE, pan=-1.0)
    [(_, left, right)] = browser.played
    assert left > 0.9 and right == pytest.approx(0.0)


def test_a_sound_that_could_not_start_may_be_tried_again(runner) -> None:
    browser = FakeBrowser()
    service = loaded_service(runner, browser)
    browser.ready = False
    service.play(SoundCue.HIT_BLADE)
    browser.ready = True
    service.play(SoundCue.HIT_BLADE)
    assert len(browser.played) == 1


def test_synthesized_clips_reach_the_browser_with_one_row_per_ear() -> None:
    browser = FakeBrowser()
    clip = np.column_stack([np.full(100, 2.0), np.full(100, -0.5)])
    WebEffectsPlayer(browser).convert(clip)
    [(samples, rate)] = browser.added
    assert samples.shape == (2, 100) and samples.dtype == np.float32 and rate == SAMPLE_RATE
    assert samples[0].max() == 1.0 and samples[1].max() == -0.5


def test_the_desktop_still_plays_through_the_mixer(runner) -> None:
    service = AudioServiceFactory.create(runner, True)
    for _ in SoundCue:
        service.update(0.1)
    assert not pygame.mixer.get_busy()
    service.play(SoundCue.HIT_BLADE)
    assert pygame.mixer.get_busy()
    service.shutdown()
    assert not pygame.mixer.get_busy()


def test_the_mixer_player_sets_a_volume_for_each_ear(runner) -> None:
    player = MixerEffectsPlayer(PcmConverter.from_mixer())
    sound = player.convert(np.zeros((SAMPLE_RATE, 2)))
    assert player.play(sound, 0.5, 0.25)
    assert sound.get_num_channels() == 1
