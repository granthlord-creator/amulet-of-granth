"""
Classes or Structs:
    PracticeLoadingState: Loading screen of the practice floor.

Purpose:
    This module opens the practice floor from the title menu or before the first run.
    It remembers where the player wants to go afterwards.
    Like the arena, the practice is never saved and leaves a real run alone.

Description:
    PracticeLoadingState is a DebugLoadingState with its own job, text and way to open the run.
    The seed is always the same, so everybody practises under the same conditions.
    The BuildPracticeJob runs on a worker thread through the TaskRunner.
"""

from __future__ import annotations

from aog.app.app_services import AppServices
from aog.concurrency.task_handle import TaskHandle
from aog.factories.practice_plan_loader import PracticePlanLoader
from aog.states.debug.debug_loading_state import DebugLoadingState
from aog.states.game_state_machine import GameStateMachine
from aog.states.practice.build_practice_job import BuildPracticeJob
from aog.states.practice.practice_timeline_factory import PracticeTimelineFactory
from aog.states.state_factory_protocol import StateFactoryProtocol
from aog.timeline.timeline import Timeline

PRACTICE_SEED = 7


class PracticeLoadingState(DebugLoadingState):
    message = "Setting up..."

    def __init__(
        self,
        services: AppServices,
        machine: GameStateMachine,
        states: StateFactoryProtocol,
        first_run: bool,
    ) -> None:
        self._plan = PracticePlanLoader().load()
        self._first_run = first_run
        super().__init__(services, machine, states, self._plan.hero.choice)

    def _submit(self) -> TaskHandle[Timeline]:
        factory = PracticeTimelineFactory(self._services.assets.rules)
        return self._services.runner.submit(BuildPracticeJob(factory, PRACTICE_SEED, self._plan))

    def _open(self, timeline: Timeline) -> None:
        self._machine.change(
            self._states.practice_playing(timeline, self._plan, self._first_run)
        )
