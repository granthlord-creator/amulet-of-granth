"""
Classes or Structs:
    DebugPlayingState: The playing screen of the debug arena, with its separate tool window.

Purpose:
    This module runs the arena exactly like a real run while a second window shows the tools.
    Input from the tool window goes to the immediate-mode panel and never reaches the game.
    Debug runs are never saved, and a visit starts with the tool window closed.

Description:
    DebugPlayingState subclasses PlayingState and overrides save and finish so no save job runs.
    Events are routed by their window attribute, and a pending tile pick takes the next game click.
    The window comes from an injected factory, so tests use an OffscreenDebugWindow instead.
"""

from __future__ import annotations

import logging
from collections.abc import Callable

import pygame

from aog.app.app_services import AppServices
from aog.rendering.constants import SCREEN_WIDTH
from aog.states.debug.debug_controller import DebugController
from aog.states.game_state_machine import GameStateMachine
from aog.states.playing.play_outcome import PlayOutcome
from aog.states.playing.playing_state import PlayingState
from aog.states.state_factory_protocol import StateFactoryProtocol
from aog.timeline.timeline import Timeline
from aog.ui.debug.debug_panel import DebugPanel
from aog.ui.debug.debug_window import DebugWindow
from aog.ui.debug.debug_window_protocol import DebugWindowProtocol
from aog.ui.debug.imgui import ImguiContext
from aog.ui.theme.constants import SAND

logger = logging.getLogger(__name__)

TOGGLE_KEY = pygame.K_F12
PANEL_FONT_SIZE = 22
PICK_TOP = 130
WindowFactory = Callable[[], DebugWindowProtocol]


class DebugPlayingState(PlayingState):
    def __init__(
        self,
        services: AppServices,
        machine: GameStateMachine,
        states: StateFactoryProtocol,
        timeline: Timeline,
        window_factory: WindowFactory | None = None,
        tools: bool = True,
    ) -> None:
        super().__init__(services, machine, states, timeline)
        self.debug = DebugController(self.controller)
        self.imgui = ImguiContext(services.fonts.get(PANEL_FONT_SIZE))
        self.panel = DebugPanel()
        self._window_factory: WindowFactory = window_factory or DebugWindow.open
        self.window: DebugWindowProtocol | None = None
        self._tools = tools

    def enter(self) -> None:
        if self._tools:
            self.open_window()

    def leave(self) -> None:
        super().leave()
        self.close_window()

    def open_window(self) -> None:
        if self.window is None:
            try:
                self.window = self._window_factory()
            except pygame.error:
                logger.exception("could not open the debug window")

    def toggle_window(self) -> None:
        if self.window is None:
            self.open_window()
        else:
            self.close_window()

    def close_window(self) -> None:
        if self.window is not None:
            self.window.close()
            self.window = None

    def save(self) -> None:
        """Debug runs are never saved."""
        self.session.banner.show("Debug runs are not saved", 1.2)

    def autosave(self) -> None:
        """Debug runs are never saved, and arriving somewhere is no reason to say so."""

    def suspend(self) -> None:
        """Debug runs leave the real save alone."""

    def finish(self, outcome: PlayOutcome) -> None:
        self.close_window()
        if outcome is not PlayOutcome.RESTART:
            self._machine.change(self._states.title())
        elif self._tools:
            self._machine.change(self._states.debug_loading(self.session.timeline.choice))
        else:
            self._machine.change(self._states.crypt_heroes())

    def handle_event(self, event: pygame.event.Event) -> None:
        if event.type == pygame.QUIT:
            self._machine.quit()
        elif self.window is not None and self.window.owns(event):
            if event.type == pygame.WINDOWCLOSE:
                self.close_window()
            else:
                self.imgui.feed(event)
        elif event.type == pygame.WINDOWCLOSE:
            self._machine.quit()
        elif event.type == pygame.KEYDOWN and event.key == TOGGLE_KEY:
            self.toggle_window()
        elif not self._handle_pick(event):
            super().handle_event(event)

    def _handle_pick(self, event: pygame.event.Event) -> bool:
        if self.debug.pending is None:
            return False
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            self.debug.pick_at(self.session.camera.screen_to_tile(*event.pos))
            return True
        cancel_click = event.type == pygame.MOUSEBUTTONDOWN and event.button == 3
        if cancel_click or (event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE):
            self.debug.cancel_pick()
            return True
        return False

    def update(self, dt: float) -> None:
        super().update(dt)
        if self.window is not None:
            self.panel.run_frame(self.imgui, self.window.surface(), self.debug)

    def draw(self, screen: pygame.Surface) -> None:
        super().draw(screen)
        if self.debug.picking is not None:
            hint = f"Click a tile to spawn {self.debug.picking} (right click or Esc cancels)"
            theme = self._services.theme
            width = (theme.text.fonts.width(hint, 22) + 32) // 2 * 2
            plate = pygame.Rect(SCREEN_WIDTH // 2 - width // 2, PICK_TOP, width, 34)
            theme.frames.plate(screen, plate)
            theme.text.draw(screen, hint, (plate.centerx, plate.y + 11), SAND, center=True)
        if self.window is not None:
            self.window.flip()
