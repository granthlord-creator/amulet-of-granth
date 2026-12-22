"""
Classes or Structs:
    PlayingState: The screen where a run is played.

Purpose:
    This module runs a game in progress from input to drawing.
    It wires the session, the controls, the autopilot, the feedback effects and the view together.
    It also saves or deletes the run when the player quits, dies or wins.

Description:
    PlayingState is a concrete State of the GameStateMachine and picks an input mode State per
    event.
    Feedback Observers subscribe to the shared EventBus on construction and unsubscribe on leave.
    Saving, deleting and future peeking run on worker threads through the TaskRunner.
"""

from __future__ import annotations

import pygame

from aog.ai.auto_attack_strategy import AutoAttackStrategy
from aog.ai.auto_explore_strategy import AutoExploreStrategy
from aog.app.app_services import AppServices
from aog.concurrency.task_handle import TaskHandle
from aog.effects.combat_feedback import CombatFeedback
from aog.effects.effects_layer import EffectsLayer
from aog.effects.feedback_context import FeedbackContext
from aog.effects.impact_tracker import ImpactTracker
from aog.effects.item_feedback import ItemFeedback
from aog.effects.magic_feedback import MagicFeedback
from aog.effects.status_feedback import StatusFeedback
from aog.effects.time_feedback import TimeFeedback
from aog.input.constants import REWIND_REPEAT
from aog.input.key_mapper import KeyMapper
from aog.persistence.delete_save_job import DeleteSaveJob
from aog.persistence.save_game_job import SaveGameJob
from aog.states.base_game_state import BaseGameState
from aog.states.game_state_machine import GameStateMachine
from aog.states.playing.auto_pilot import AutoPilot
from aog.states.playing.game_session import GameSession
from aog.states.playing.modes.base_play_mode import BasePlayMode
from aog.states.playing.modes.blink_mode import BlinkMode
from aog.states.playing.modes.field_mode import FieldMode
from aog.states.playing.modes.help_mode import HelpMode
from aog.states.playing.modes.inventory_mode import InventoryMode
from aog.states.playing.modes.pause_mode import PauseMode
from aog.states.playing.play_outcome import PlayOutcome
from aog.states.playing.player_controller import PlayerController
from aog.states.playing.playing_view import PlayingView
from aog.states.state_factory_protocol import StateFactoryProtocol
from aog.timeline.future_simulator import FutureSimulator
from aog.timeline.peek_service import PeekService
from aog.timeline.timeline import Timeline
from aog.ui.constants import HUD_PLATES
from aog.ui.hotbar import Hotbar
from aog.ui.inventory.inventory_controller import InventoryController
from aog.ui.inventory.inventory_layout import InventoryLayout
from aog.ui.pause_menu import PauseMenu


class PlayingState(BaseGameState):
    def __init__(
        self,
        services: AppServices,
        machine: GameStateMachine,
        states: StateFactoryProtocol,
        timeline: Timeline,
    ) -> None:
        self._services = services
        self._machine = machine
        self._states = states
        rng, bus = services.cosmetic_rng, services.bus
        self.session = GameSession(timeline, bus, EffectsLayer(rng), ImpactTracker(rng))
        context = FeedbackContext(
            self.session,
            self.session.effects,
            self.session.impact,
            self.session.visuals,
            self.session.banner,
        )
        self._feedback = [
            kind(bus, context)
            for kind in (CombatFeedback, StatusFeedback, ItemFeedback, MagicFeedback, TimeFeedback)
        ]
        autopilot = AutoPilot(self.session, AutoExploreStrategy())
        self.session.floor_listeners.append(autopilot.reset)
        self.controller = PlayerController(self.session, autopilot, AutoAttackStrategy())
        bag_size = timeline.rules.content.progression.inventory_size
        self.inventory = InventoryController(self.controller, InventoryLayout(bag_size))
        self.hotbar = Hotbar(services.theme)
        peek = PeekService(services.runner, FutureSimulator(timeline.rules))
        pause = PauseMenu(services.theme)
        self.view = PlayingView(services, self.hotbar, pause, peek)
        self._field = FieldMode(self.controller, KeyMapper(), self.click, self.save)
        self._bag = InventoryMode(self.controller, self.inventory)
        self._pause = PauseMode(self.controller, pause)
        self._help = HelpMode(self.controller)
        self._leaving: TaskHandle[bool] | None = None
        self._blink = BlinkMode(self.controller, self.session.camera)
        self.clock = 0.0

    def leave(self) -> None:
        for feedback in self._feedback:
            for subscription in feedback.subscriptions:
                subscription.close()

    @property
    def mode(self) -> BasePlayMode:
        if self.controller.show_help:
            return self._help
        if self.controller.paused:
            return self._pause
        if self.controller.inventory_open:
            return self._bag
        if self.controller.blink_for is not None:
            return self._blink
        return self._field

    def handle_event(self, event: pygame.event.Event) -> None:
        if event.type == pygame.QUIT:
            self.finish(PlayOutcome.QUIT)
            return
        if self._leaving is not None:
            return
        outcome = self.mode.handle_event(event)
        if outcome is not None:
            self.finish(outcome)

    def click(self, pos: tuple[int, int]) -> None:
        if self.controller.blink_for is not None:
            self.controller.blink_at(self.session.camera.screen_to_tile(*pos))
            return
        slot = self.hotbar.slot_at(pos)
        if slot is not None:
            self.controller.use_slot(slot)
        elif any(plate.collidepoint(pos) for plate in HUD_PLATES):
            return
        elif self.session.world.player.alive:
            self.controller.click_tile(self.session.camera.screen_to_tile(*pos))

    def save(self) -> TaskHandle[bool]:
        record = self._services.assets.serializer.to_record(self.session.timeline)
        return self._services.runner.submit(SaveGameJob(self._services.saves, record))

    def finish(self, outcome: PlayOutcome) -> None:
        keep = outcome is not PlayOutcome.FINISHED and self.session.world.player.alive
        job = self.save() if keep else self._services.runner.submit(self._delete_job())
        if outcome is PlayOutcome.QUIT:
            self._machine.quit()
        else:
            self._leaving = job

    def _delete_job(self) -> DeleteSaveJob:
        return DeleteSaveJob(self._services.saves)

    def update(self, dt: float) -> None:
        self.clock += dt
        if self._leaving is not None:
            # The title looks for a save, so wait until the file is really up to date.
            if self._leaving.is_done():
                self._leaving = None
                self._machine.change(self._states.title())
            return
        session, controller = self.session, self.controller
        session.impact.update(dt)
        session.banner.update(dt)
        if controller.rewind_held:
            controller.rewind_timer -= dt
            if controller.rewind_timer <= 0:
                controller.rewind()
                controller.rewind_timer = REWIND_REPEAT
        if session.impact.consume_hitstop(dt):
            return
        controller.autopilot.update(dt)
        session.update(dt)

    def draw(self, screen: pygame.Surface) -> None:
        self.view.draw(screen, self.session, self.controller, self.inventory, self.clock)
