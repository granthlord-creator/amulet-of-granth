"""
Classes or Structs:
    BuildPracticeJob: Background job that builds a run on the practice floor.

Purpose:
    This module creates the practice world off the main thread, like a new game.
    The window keeps drawing while the hero and the rooms are set up.
    Nothing it builds is ever saved.

Description:
    BuildPracticeJob implements BaseJob around PracticeTimelineFactory.create.
    It carries only the seed, the PracticePlan and the shared immutable rules.
    The main thread adopts the returned Timeline as the live run.
"""

from __future__ import annotations

from aog.concurrency.base_job import BaseJob
from aog.concurrency.cancellation_token import CancellationToken
from aog.content.practice_plan import PracticePlan
from aog.states.practice.practice_timeline_factory import PracticeTimelineFactory
from aog.timeline.timeline import Timeline


class BuildPracticeJob(BaseJob[Timeline]):
    def __init__(self, factory: PracticeTimelineFactory, seed: int, plan: PracticePlan) -> None:
        self._factory = factory
        self._seed = seed
        self._plan = plan

    @property
    def key(self) -> str:
        return f"practice-{self._seed}"

    def run(self, token: CancellationToken) -> Timeline:
        return self._factory.create(self._seed, self._plan)
