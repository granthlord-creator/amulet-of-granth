"""
Classes or Structs:
    StairsLesson: Teaches taking the stairs, which ends the practice.

Purpose:
    This module teaches how to leave a floor.
    One key walks to the stairs and also takes them.
    Until the stairs are found, it keeps reminding the player to explore.

Description:
    StairsLesson asks the TravelPlanner whether the stairs down are known.
    It is never done by itself, because the guide ends the practice on the next floor.
    It is a concrete Strategy that only reads the LessonScene.
"""

from __future__ import annotations

from aog.states.practice.lesson_scene import LessonScene
from aog.states.practice.lessons.base_lesson import BaseLesson
from aog.ui.cue import Cue


class StairsLesson(BaseLesson):
    def cues(self, scene: LessonScene) -> tuple[Cue, ...]:
        if scene.controller.autopilot.exploring:
            return ()
        stairs = scene.controller.travel.known_stairs_down()
        if stairs is None:
            return (Cue("Explore", ("explore",), tile=scene.here),)
        return (Cue("Go down", ("stairs",), tile=stairs),)

    def done(self, scene: LessonScene) -> bool:
        return False
