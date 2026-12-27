"""
Classes or Structs:
    FutureSimulationJob: Background job that runs the future simulator on a world copy.

Purpose:
    This module moves peek simulation off the main thread.
    Simulating several turns of monster pathfinding can take longer than a frame.
    The interface keeps animating while the preview is computed.

Description:
    FutureSimulationJob implements BaseJob around a world copy made on the main thread.
    The copy is owned by the job alone, so no lock is needed.
    It returns a frozen FuturePreview tagged with the timeline revision it was made for.
"""

from __future__ import annotations

from aog.concurrency.base_job import BaseJob
from aog.concurrency.cancellation_token import CancellationToken
from aog.ecs.world import World
from aog.timeline.future_preview import FuturePreview
from aog.timeline.future_simulator import FutureSimulator


class FutureSimulationJob(BaseJob[FuturePreview]):
    def __init__(
        self, simulator: FutureSimulator, world_copy: World, turns: int, revision: int
    ) -> None:
        self._simulator = simulator
        self._world = world_copy
        self._turns = turns
        self._revision = revision

    @property
    def key(self) -> str:
        return f"peek-r{self._revision}-t{self._turns}"

    def run(self, token: CancellationToken) -> FuturePreview:
        return self._simulator.simulate(self._world, self._turns, self._revision, token)
