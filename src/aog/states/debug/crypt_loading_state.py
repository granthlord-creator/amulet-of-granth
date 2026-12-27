"""
Classes or Structs:
    CryptLoadingState: Loading screen of a visit to the Crypts.

Purpose:
    This module opens the Crypts for the hero that was chosen in the menu.
    Every visit gets new maps, so there is something new to see each time.
    Like the arena, a visit is never saved and leaves a real run alone.

Description:
    CryptLoadingState is a DebugLoadingState with its own job, text and way to open the run.
    The seed comes from the launch options, or from the clock when none was given.
    The debug tools stay closed at first, because this is a place to walk around in.
"""

from __future__ import annotations

import time

from aog.app.app_services import AppServices
from aog.concurrency.task_handle import TaskHandle
from aog.content.ready_hero import ReadyHero
from aog.states.debug.build_crypt_visit_job import BuildCryptVisitJob
from aog.states.debug.crypt_visit_factory import CryptVisitFactory
from aog.states.debug.debug_loading_state import DebugLoadingState
from aog.states.game_state_machine import GameStateMachine
from aog.states.state_factory_protocol import StateFactoryProtocol
from aog.timeline.timeline import Timeline

SEED_RANGE = 2**31


class CryptLoadingState(DebugLoadingState):
    message = "Descending into the Crypts..."

    def __init__(
        self,
        services: AppServices,
        machine: GameStateMachine,
        states: StateFactoryProtocol,
        hero: ReadyHero,
    ) -> None:
        super().__init__(services, machine, states, hero.choice)
        self._hero = hero

    def _submit(self) -> TaskHandle[Timeline]:
        seed = self._services.options.seed
        if seed is None:
            seed = int(time.time() * 1000) % SEED_RANGE
        factory = CryptVisitFactory(self._services.assets.rules)
        return self._services.runner.submit(BuildCryptVisitJob(factory, seed, self._hero))

    def _open(self, timeline: Timeline) -> None:
        self._machine.change(self._states.debug_playing(timeline, tools=False))
