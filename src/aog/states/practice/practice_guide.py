"""
Classes or Structs:
    PracticeGuide: Leads the player from room to room and from lesson to lesson.

Purpose:
    This module decides which bubbles are on the screen.
    A player who runs ahead is never held back, because the next room skips what is left.
    A fallen hero starts the same room again, unhurt and with full Sands.

Description:
    PracticeGuide runs the lessons, which are Strategies, in the order of the PracticePlan.
    It keeps a clone of the world as a Memento whenever the hero enters a new room.
    It runs on the main thread, once per frame, after the game itself has moved.
"""

from __future__ import annotations

from aog.ecs.world import World
from aog.rendering.constants import GOLD
from aog.states.practice.lesson_scene import LessonScene
from aog.states.practice.lessons import LESSONS, BaseLesson
from aog.states.practice.practice_timeline_factory import PRACTICE_FLOOR
from aog.ui.cue import Cue


class PracticeGuide:
    def __init__(self, scene: LessonScene) -> None:
        self._scene = scene
        self._waiting: list[BaseLesson] = []
        self._entered: World = scene.world.clone()

    @property
    def finished(self) -> bool:
        """The hero has taken the stairs."""
        return self._scene.world.floor != PRACTICE_FLOOR

    @property
    def lesson(self) -> BaseLesson | None:
        return self._waiting[0] if self._waiting else None

    def update(self, dt: float) -> None:
        scene = self._scene
        if self.finished:
            return
        if not scene.world.hero.alive:
            self._start_again()
        room = scene.plan.room_at(scene.here)
        if room is not None and room > scene.room:
            self._enter(room)
        if self.lesson is not None:
            self.lesson.watch(scene, dt)
        while self.lesson is not None and self.lesson.done(scene):
            self._waiting.pop(0)
            if self.lesson is not None:
                self.lesson.begin(scene)

    def _enter(self, room: int) -> None:
        self._scene.room = room
        self._entered = self._scene.world.clone()
        self._light_up(room)
        self._begin_room()

    def _light_up(self, room: int) -> None:
        """Show the whole room, so a click on its way out works; the last one is to explore."""
        rooms = self._scene.plan.rooms
        if room == len(rooms) - 1:
            return
        area, door = rooms[room], rooms[room + 1].door
        assert door is not None
        columns = slice(min(area.left - 1, door[0]), max(area.right + 1, door[0]) + 1)
        rows = slice(min(area.top - 1, door[1]), max(area.bottom + 1, door[1]) + 1)
        self._scene.session.explored[columns, rows] = True

    def _begin_room(self) -> None:
        scene = self._scene
        self._waiting = [LESSONS[key]() for key in scene.plan.rooms[scene.room].lessons]
        self._waiting[0].begin(scene)

    def _start_again(self) -> None:
        scene = self._scene
        world = self._entered.clone()
        world.hero.health.hp = scene.session.rules.stats.max_hp(world.hero)
        scene.controller.leave_screens()
        scene.session.return_to(world)
        scene.session.flash("Try again", GOLD)
        self._begin_room()

    def cues(self) -> tuple[Cue, ...]:
        """The bubbles of the running lesson, or the way to the next room."""
        scene = self._scene
        if self.finished:
            return ()
        rooms, room = scene.plan.rooms, scene.plan.room_at(scene.here)
        if self.lesson is not None:
            if room == scene.room or scene.nearest_seen() is not None:
                return self.lesson.cues(scene)
            if room is None:
                return (Cue("Go back", tile=scene.middle),)
        if room is None or room + 1 >= len(rooms):
            return ()
        return (Cue("This way", tile=rooms[room + 1].door),)
