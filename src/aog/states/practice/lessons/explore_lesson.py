"""
Classes or Structs:
    ExploreLesson: Teaches exploring with one key.

Purpose:
    This module teaches the key that saves the most walking.
    The last part of the floor has side rooms, so there is something to explore.
    Nobody has to use it, because the stairs can be found on foot.

Description:
    ExploreLesson remembers whether the autopilot was seen exploring.
    It is also done when the player has already seen the stairs.
    It is a concrete Strategy that only reads the LessonScene.
"""

from __future__ import annotations

from aog.states.practice.lesson_scene import LessonScene
from aog.states.practice.lessons.base_lesson import BaseLesson
from aog.ui.cue import Cue


class ExploreLesson(BaseLesson):
    def __init__(self) -> None:
        self._explored = False

    def begin(self, scene: LessonScene) -> None:
        self._explored = False

    def watch(self, scene: LessonScene, dt: float) -> None:
        self._explored = self._explored or scene.controller.autopilot.exploring

    def cues(self, scene: LessonScene) -> tuple[Cue, ...]:
        return (Cue("Explore", ("explore",), tile=scene.here),)

    def done(self, scene: LessonScene) -> bool:
        return self._explored or scene.controller.travel.known_stairs_down() is not None
