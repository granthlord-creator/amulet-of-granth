"""
Classes or Structs:
    PracticePlayingState: The playing screen with lesson bubbles on top.

Purpose:
    This module runs the practice floor exactly like a real run and adds the bubbles.
    A player who came here before their first run goes on to make a hero.
    Nothing here is saved, so a real run that is waiting stays untouched.

Description:
    PracticePlayingState subclasses PlayingState and overrides save, autosave, suspend and finish.
    After every update it lets the PracticeGuide look at the game.
    Bubbles are only drawn over the map and the bag, never over menus.
"""

from __future__ import annotations

import pygame

from aog.app.app_services import AppServices
from aog.content.practice_plan import PracticePlan
from aog.rendering.constants import TILE
from aog.states.game_state_machine import GameStateMachine
from aog.states.playing.play_outcome import PlayOutcome
from aog.states.playing.playing_state import PlayingState
from aog.states.practice.lesson_scene import LessonScene
from aog.states.practice.practice_guide import PracticeGuide
from aog.states.state_factory_protocol import StateFactoryProtocol
from aog.timeline.timeline import Timeline
from aog.ui.constants import HUD_PLATES
from aog.ui.cue import Cue
from aog.ui.cue_bubble import CueBubble

NOT_SAVED = "Practice is not saved."


class PracticePlayingState(PlayingState):
    def __init__(
        self,
        services: AppServices,
        machine: GameStateMachine,
        states: StateFactoryProtocol,
        timeline: Timeline,
        plan: PracticePlan,
        first_run: bool,
    ) -> None:
        super().__init__(services, machine, states, timeline)
        self._first_run = first_run
        self.view.pause.note = NOT_SAVED
        self.view.prompts = False  # The bubbles say the same thing.
        self.guide = PracticeGuide(
            LessonScene(self.session, self.controller, self.inventory, self.hotbar, plan)
        )
        self._bubble = CueBubble(services.theme)

    def save(self) -> None:
        self.session.banner.show(NOT_SAVED, 1.2)

    def autosave(self) -> None:
        """The practice is never saved."""

    def suspend(self) -> None:
        """A hidden browser tab leaves the real save alone."""

    def finish(self, outcome: PlayOutcome) -> None:
        if outcome is PlayOutcome.QUIT:
            self._machine.quit()
        else:
            self._machine.change(self._states.title())

    def update(self, dt: float) -> None:
        super().update(dt)
        self.guide.update(dt)
        if self.guide.finished:
            states = self._states
            self._machine.change(
                states.character_select(None) if self._first_run else states.title()
            )

    def cues(self) -> tuple[Cue, ...]:
        """The bubbles that fit the open screen."""
        if self.mode not in (self._field, self._bag):
            return ()
        in_bag = self.mode is self._bag
        return tuple(cue for cue in self.guide.cues() if cue.in_bag is in_bag)

    def draw(self, screen: pygame.Surface) -> None:
        super().draw(screen)
        in_bag = self.mode is self._bag
        taken = [] if in_bag else [*HUD_PLATES, *(slot.rect for slot in self.hotbar.slots)]
        for cue in self.cues():
            target = cue.rect or self._on_map(cue)
            taken.append(self._bubble.draw(screen, cue, target, taken, self.clock))

    def _on_map(self, cue: Cue) -> pygame.Rect:
        assert cue.tile is not None
        left, top = self.session.camera.offset()
        x, y = cue.tile
        return pygame.Rect(x * TILE + left, y * TILE + top, TILE, TILE)
