"""
Classes or Structs:
    BaseLesson: Abstract base class of everything the practice floor teaches.

Purpose:
    This module defines what a lesson is.
    A lesson shows bubbles until the player has done the thing themselves.
    It never blocks a key, so the player is always free to try something else.

Description:
    BaseLesson is the interface of a Strategy with one subclass per lesson.
    The guide calls begin once, then watch every frame, and moves on when done returns True.
    Begin must reset everything, because a fallen hero starts the lessons of a room again.
"""

from __future__ import annotations

from abc import ABC, abstractmethod

from aog.states.practice.lesson_scene import LessonScene
from aog.ui.cue import Cue


class BaseLesson(ABC):
    def begin(self, scene: LessonScene) -> None:
        """Forget earlier tries and remember how things stand now."""

    def watch(self, scene: LessonScene, dt: float) -> None:
        """Look at the game once per frame."""

    @abstractmethod
    def cues(self, scene: LessonScene) -> tuple[Cue, ...]:
        """The bubbles to show right now."""

    @abstractmethod
    def done(self, scene: LessonScene) -> bool:
        """Whether the player has done it."""
