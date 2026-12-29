"""
Classes or Structs:
    MoveLesson: Teaches the movement keys.

Purpose:
    This module teaches the first thing anyone needs, which is walking.
    The keys stand right above the hero.
    Walking with the mouse counts as well.

Description:
    MoveLesson remembers where the hero stood when the lesson began.
    It is done once the hero is a few tiles away.
    It is a concrete Strategy that only reads the LessonScene.
"""

from __future__ import annotations

from aog.core.types import Point
from aog.states.practice.lesson_scene import LessonScene
from aog.states.practice.lessons.base_lesson import BaseLesson
from aog.ui.cue import Cue

ENOUGH_STEPS = 2
KEYS = ("move_up", "move_left", "move_down", "move_right")


class MoveLesson(BaseLesson):
    def __init__(self) -> None:
        self._origin: Point = (0, 0)

    def begin(self, scene: LessonScene) -> None:
        self._origin = scene.here

    def cues(self, scene: LessonScene) -> tuple[Cue, ...]:
        return (Cue("Move", KEYS, tile=scene.here),)

    def done(self, scene: LessonScene) -> bool:
        (x, y), (ox, oy) = scene.here, self._origin
        return max(abs(x - ox), abs(y - oy)) >= ENOUGH_STEPS
