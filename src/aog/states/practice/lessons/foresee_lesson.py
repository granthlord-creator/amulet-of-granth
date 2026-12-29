"""
Classes or Structs:
    ForeseeLesson: Teaches looking at the next turns.

Purpose:
    This module teaches holding the key that shows the future.
    An archer stands ready, so the future holds something worth seeing.
    Looking is free, so the player can try it as often as they like.

Description:
    ForeseeLesson adds up the time in which the preview was open.
    It is done after a short look, or when nobody is left to look at.
    It is a concrete Strategy that only reads the LessonScene.
"""

from __future__ import annotations

from aog.states.practice.lesson_scene import LessonScene
from aog.states.practice.lessons.base_lesson import BaseLesson
from aog.ui.cue import Cue

LONG_ENOUGH = 0.8


class ForeseeLesson(BaseLesson):
    def __init__(self) -> None:
        self._looked = 0.0

    def begin(self, scene: LessonScene) -> None:
        self._looked = 0.0

    def watch(self, scene: LessonScene, dt: float) -> None:
        if scene.controller.peek_active:
            self._looked += dt

    def cues(self, scene: LessonScene) -> tuple[Cue, ...]:
        if scene.nearest_seen() is None:
            return (Cue("Walk here", tile=scene.middle),)
        return (Cue("Hold: see the future", ("peek",), tile=scene.here),)

    def done(self, scene: LessonScene) -> bool:
        return self._looked >= LONG_ENOUGH or not scene.foes()
