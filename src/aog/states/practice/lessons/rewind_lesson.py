"""
Classes or Structs:
    RewindLesson: Teaches taking back a turn with a Time Sand.

Purpose:
    This module teaches the one thing no other game has.
    The hero first takes a real blow, so the player has a reason to undo it.
    Somebody who wins without a scratch is asked to take back a turn anyway.

Description:
    RewindLesson compares the hero's health between frames to notice a blow.
    It fills the Time Sands when it begins, because an eager player may have spent them all.
    It is done when the Timeline has counted a rewind.
"""

from __future__ import annotations

from aog.states.practice.lesson_scene import LessonScene
from aog.states.practice.lessons.base_lesson import BaseLesson
from aog.ui.cue import Cue


class RewindLesson(BaseLesson):
    def __init__(self) -> None:
        self._rewinds = 0
        self._health = 0
        self._hurt = False

    def begin(self, scene: LessonScene) -> None:
        timeline = scene.session.timeline
        timeline.sand = timeline.max_sand
        self._rewinds = timeline.rewinds
        self._health = scene.world.hero.health.hp
        self._hurt = False

    def watch(self, scene: LessonScene, dt: float) -> None:
        health = scene.world.hero.health.hp
        self._hurt = self._hurt or health < self._health
        self._health = health

    def cues(self, scene: LessonScene) -> tuple[Cue, ...]:
        if self._hurt:
            return (Cue("Undo that hit!", ("rewind",), tile=scene.here),)
        foe = scene.nearest_seen()
        if foe is not None:
            return (Cue("Attack", ("attack",), tile=foe.position.point),)
        return () if scene.foes() else (Cue("Undo a turn", ("rewind",), tile=scene.here),)

    def done(self, scene: LessonScene) -> bool:
        return scene.session.timeline.rewinds > self._rewinds
