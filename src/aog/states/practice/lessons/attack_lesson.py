"""
Classes or Structs:
    AttackLesson: Teaches fighting the monsters of a room.

Purpose:
    This module teaches the attack key, which also walks up to the enemy.
    The bubble hangs over the nearest monster of the room.
    Later rooms use it again, so nobody leaves a hunter behind them.

Description:
    AttackLesson asks the LessonScene for the living monsters of the current room.
    It is done when none of them is left.
    It is a concrete Strategy that only reads the LessonScene.
"""

from __future__ import annotations

from aog.states.practice.lesson_scene import LessonScene
from aog.states.practice.lessons.base_lesson import BaseLesson
from aog.ui.cue import Cue


class AttackLesson(BaseLesson):
    def cues(self, scene: LessonScene) -> tuple[Cue, ...]:
        foe = scene.nearest_seen()
        return (Cue("Attack", ("attack",), tile=foe.position.point),) if foe else ()

    def done(self, scene: LessonScene) -> bool:
        return not scene.foes()
