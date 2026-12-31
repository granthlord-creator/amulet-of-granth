"""
Classes or Structs:
    RestLesson: Teaches resting right after a hard fight.

Purpose:
    This module shows the only way back to full health.
    The hero has just fought three rats, so a rest is worth its price.
    The bubble names that price, which is a Dream Sand and never a Time Sand.

Description:
    RestLesson fills the Dream Sands when it begins, because an early rest may have used them.
    It is done when health and mana are full, so a hero without a scratch skips it.
    While a rest is refused, it asks the player to wait until the refusal has passed.
"""

from __future__ import annotations

from aog.states.practice.lesson_scene import LessonScene
from aog.states.practice.lessons.base_lesson import BaseLesson
from aog.systems.constants import REST_DREAMS
from aog.ui.cue import Cue

REST = "rest"


class RestLesson(BaseLesson):
    def begin(self, scene: LessonScene) -> None:
        timeline = scene.session.timeline
        timeline.dreams = timeline.max_dreams

    def cues(self, scene: LessonScene) -> tuple[Cue, ...]:
        if scene.session.rules.rests.refusal(scene.world) is not None:
            return (Cue("Wait", ("wait",), tile=scene.here),)
        slot = next(slot for slot in scene.hotbar.slots if slot.slot_id == REST)
        return (Cue(f"Rest: {REST_DREAMS} Dream Sand", (REST,), rect=slot.rect),)

    def done(self, scene: LessonScene) -> bool:
        return scene.session.rules.rests.is_fresh(scene.world.player)
