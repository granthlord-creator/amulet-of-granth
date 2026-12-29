"""
Classes or Structs:
    DodgeLesson: Teaches stepping out of the way of a shot.

Purpose:
    This module teaches what the red tiles mean.
    The hero waits for the archer's arrow and then steps aside.
    A hit is no failure, because the next arrow comes soon.

Description:
    DodgeLesson watches whether the path of a hostile shot crosses the hero's tile.
    It is done when such a danger has passed without any lost health.
    It also ends when the archer is dead.
"""

from __future__ import annotations

from aog.core.constants import TICK
from aog.states.practice.lesson_scene import LessonScene
from aog.states.practice.lessons.base_lesson import BaseLesson
from aog.systems.projectiles.threat_forecast import ThreatForecast
from aog.ui.cue import Cue


class DodgeLesson(BaseLesson):
    def __init__(self) -> None:
        self._health: int | None = None
        self._dodged = False

    def begin(self, scene: LessonScene) -> None:
        self._health, self._dodged = None, False

    @staticmethod
    def _in_danger(scene: LessonScene) -> bool:
        world = scene.world
        forecasts = (ThreatForecast.of(world, p, TICK) for p in ThreatForecast.hostile(world))
        return any(scene.here in (*f.soon, *f.later) for f in forecasts)

    def watch(self, scene: LessonScene, dt: float) -> None:
        health = scene.world.hero.health.hp
        if self._in_danger(scene):
            self._health = health
        elif self._health is not None:
            self._dodged = self._dodged or health >= self._health
            self._health = None

    def cues(self, scene: LessonScene) -> tuple[Cue, ...]:
        if self._in_danger(scene):
            return (Cue("Step off the red!", tile=scene.here),)
        if scene.nearest_seen() is None:
            return (Cue("Walk here", tile=scene.middle),)
        return (Cue("Wait for the shot", ("wait",), tile=scene.here),)

    def done(self, scene: LessonScene) -> bool:
        return self._dodged or not scene.foes()
