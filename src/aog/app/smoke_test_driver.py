"""
Classes or Structs:
    SmokeTestDriver: Feeds scripted input to the playing screen and stops after a few frames.

Purpose:
    This module lets automated builds prove that the game starts, plays and draws.
    A short script performs actions such as waiting a turn or turning on peek.
    After the set number of frames it saves a screenshot and ends the run.

Description:
    SmokeTestDriver counts only frames of the PlayingState, so loading time never eats into the
    budget.
    Each frame it applies the next ScriptStep through the playing state's controller.
    Actions are rebuilt from save records with CommandFactory, so scripts use the save format.
"""

from __future__ import annotations

import logging

import pygame

from aog.app.app_config import LaunchOptions, ScriptStep
from aog.commands.command_factory import CommandFactory
from aog.states.base_game_state import BaseGameState
from aog.states.playing.playing_state import PlayingState

logger = logging.getLogger(__name__)


class SmokeTestDriver:
    def __init__(self, options: LaunchOptions) -> None:
        self._options = options
        self._script = list(options.script)
        self.frames = 0

    def before_frame(self, state: BaseGameState | None) -> None:
        if isinstance(state, PlayingState) and self._script:
            self._apply(state, self._script.pop(0))

    def after_frame(self, state: BaseGameState | None, screen: pygame.Surface) -> bool:
        """Count a played frame; True when the test run is over."""
        if not isinstance(state, PlayingState):
            return False
        self.frames += 1
        if self._options.max_frames is None or self.frames < self._options.max_frames:
            return False
        if self._options.screenshot:
            pygame.image.save(screen, self._options.screenshot)
            logger.info("smoke screenshot saved to %s", self._options.screenshot)
        return True

    @staticmethod
    def _apply(state: PlayingState, step: ScriptStep) -> None:
        controller = state.controller
        if step.kind == "action":
            command = CommandFactory.from_record(list(step.value))
            if command is not None:
                controller.act(command)
        elif step.kind == "rewind":
            controller.rewind()
        elif step.kind == "peek":
            controller.peek_toggle = bool(step.value)
        elif step.kind == "click":
            state.click(step.value)
        elif step.kind == "inv":
            controller.inventory_open = bool(step.value)
