"""
Classes or Structs:
    AbilityLesson: Teaches the first ability on the hotbar.

Purpose:
    This module teaches that every class has powers of its own.
    Three rats close in, which is the best moment for a Cleave.
    The bubble points at the button, so the hotbar is found as well.

Description:
    AbilityLesson first leads the hero into the middle and lets the monsters surround them.
    It is done when the ability is cooling down, or when the monsters are dead.
    It is a concrete Strategy that only reads the LessonScene.
"""

from __future__ import annotations

from aog.states.practice.lesson_scene import LessonScene
from aog.states.practice.lessons.base_lesson import BaseLesson
from aog.ui.cue import Cue

ABILITY = "cleave"
CROWD = 2


class AbilityLesson(BaseLesson):
    def cues(self, scene: LessonScene) -> tuple[Cue, ...]:
        foes, hero = scene.foes(), scene.world.hero.position
        if not any(foe.awareness.aware for foe in foes):
            return (Cue("Walk here", tile=scene.middle),)
        close = [foe for foe in foes if foe.position.distance_to(hero) <= 1]
        if len(close) < min(CROWD, len(foes)):
            return (Cue("Let them come", ("wait",), tile=scene.here),)
        slot = next((s for s in scene.hotbar.slots if s.slot_id == ABILITY), None)
        if slot is None:
            return ()
        return (Cue("Hit them all", (slot.key,), rect=slot.rect, shifted=slot.shifted),)

    def done(self, scene: LessonScene) -> bool:
        return scene.world.cooldowns.get(ABILITY, 0) > 0 or not scene.foes()
