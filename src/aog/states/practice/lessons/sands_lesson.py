"""
Classes or Structs:
    SandsLesson: Shows what a rewind costs and what it leaves behind.

Purpose:
    This module points at the Time Sands right after the first rewind.
    The player sees the price at the moment it was paid.
    The golden Echo gets a name too, as soon as it appears.

Description:
    SandsLesson has nothing to do in it, so it ends by itself after a few seconds.
    The place of the Sands is the plate in the bottom left corner.
    It is a concrete Strategy that only reads the LessonScene.
"""

from __future__ import annotations

from aog.states.practice.lesson_scene import LessonScene
from aog.states.practice.lessons.base_lesson import BaseLesson
from aog.timeline.timeline import TURNS_PER_SAND
from aog.ui.constants import VITALS_PLATE
from aog.ui.cue import Cue

READING_TIME = 6.0


class SandsLesson(BaseLesson):
    def __init__(self) -> None:
        self._left = READING_TIME

    def begin(self, scene: LessonScene) -> None:
        self._left = READING_TIME

    def watch(self, scene: LessonScene, dt: float) -> None:
        self._left -= dt

    def cues(self, scene: LessonScene) -> tuple[Cue, ...]:
        price = Cue(f"1 Time Sand: {TURNS_PER_SAND} turns back", rect=VITALS_PLATE)
        echo = scene.world.echo
        if echo is None or not echo.active:
            return (price,)
        return price, Cue("Your Echo", tile=echo.body.position.point)

    def done(self, scene: LessonScene) -> bool:
        return self._left <= 0
