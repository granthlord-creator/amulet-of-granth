"""
Classes or Structs:
    SneakLesson: Teaches slipping past a monster that looks away.

Purpose:
    This module teaches that not every monster has to be fought.
    A goblin works with its back to the hero and sees nothing behind it.
    One bubble names the chance, and the other shows the way out.

Description:
    SneakLesson ends by itself when the hero walks into the next room.
    It is also done when the goblin is dead or has noticed the hero.
    It is a concrete Strategy that only reads the LessonScene.
"""

from __future__ import annotations

from aog.states.practice.lesson_scene import LessonScene
from aog.states.practice.lessons.base_lesson import BaseLesson
from aog.ui.cue import Cue


class SneakLesson(BaseLesson):
    def cues(self, scene: LessonScene) -> tuple[Cue, ...]:
        foe, door = scene.nearest_seen(), scene.plan.rooms[scene.room + 1].door
        look = (Cue("It can't see behind", tile=foe.position.point),) if foe else ()
        return (*look, Cue("Sneak out", tile=door))

    def done(self, scene: LessonScene) -> bool:
        return not any(not foe.awareness.aware for foe in scene.foes())
