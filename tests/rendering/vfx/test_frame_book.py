"""
Classes or Structs:
    None (pytest functions).

Purpose:
    These tests protect the link between effects.json and the pictures on the disk.
    Every track must find its sheet, and every frame must fit on it.
    Tinting and turning must keep the art intact.

Description:
    The dummy video driver gives pygame a small surface to load pictures for.
    Each sheet is measured against the numbers in the EffectBook.
    A few single frames are then finished in different looks.
"""

from __future__ import annotations

import pygame
import pytest

from aog.effects.vfx.effect_book import EFFECTS_DIR, EffectBook
from aog.rendering.vfx.frame_book import FrameBook
from aog.rendering.vfx.frame_look import FrameLook


@pytest.fixture
def frames(monkeypatch) -> FrameBook:
    monkeypatch.setenv("SDL_VIDEODRIVER", "dummy")
    pygame.display.init()
    pygame.display.set_mode((64, 64))
    return FrameBook()


def test_every_sheet_holds_all_of_its_frames():
    book = EffectBook.shared()
    for key in book.keys:
        for track in book.get(key).tracks:
            sheet = pygame.image.load(EFFECTS_DIR / track.key / f"{track.name}.png")
            width, height = track.size
            columns, rest = divmod(sheet.get_width(), width)
            assert not rest and sheet.get_height() % height == 0, track
            assert columns * (sheet.get_height() // height) >= track.frames, track


def test_blood_takes_the_colour_of_the_victim(frames):
    track = EffectBook.shared().get("gore_death_0").tracks[0]
    green, _ = frames.frame(track, 5, FrameLook(tint=(40, 200, 60)))
    colors = {tuple(green.get_at((x, y))) for x in range(green.width) for y in range(green.height)}
    visible = [c for c in colors if c[3]]
    assert visible and all(c[1] > c[0] for c in visible)


def test_turned_frames_stay_around_their_anchor(frames):
    track = EffectBook.shared().get("firebolt").of("flight")[0]
    image, (ox, oy) = frames.frame(track, 0, FrameLook.turned(1.2))
    assert abs(ox + image.get_width() // 2) <= 2 and abs(oy + image.get_height() // 2) <= 2


def test_a_beam_is_cut_at_the_wall(frames):
    track = EffectBook.shared().get("disintegrate").of("line")[1]
    full, _ = frames.frame(track, 6)
    short, _ = frames.frame(track, 6, FrameLook.turned(0.0, reach=40))
    assert short.get_width() < full.get_width()


def test_a_clean_landing_keeps_the_arrow_but_not_the_blood(frames):
    book, clean = EffectBook.shared(), FrameLook(bloodless=True)
    for name, index, left in (("target_over", 10, True), ("target_ground", 10, False)):
        track = next(t for t in book.get("goblin_arrow").tracks if t.name == name)
        image, _ = frames.frame(track, index, clean)
        assert bool(pygame.mask.from_surface(image).count()) is left
        assert pygame.mask.from_surface(frames.frame(track, index)[0]).count()
