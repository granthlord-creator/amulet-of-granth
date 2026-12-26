"""
Classes or Structs:
    RegionRegistry: Holds every region Strategy and deals varied selections of them.

Purpose:
    This module decides which kinds of terrain appear together on one floor.
    A kind is not dealt twice before several others had their turn.
    That keeps a mixed floor from turning into one big cave or maze by chance.

Description:
    RegionRegistry owns one shared instance of every BaseRegion, since they hold no state.
    The deal method draws by weight and lowers the weight of a kind each time it is drawn.
    All randomness comes from the caller's seeded stream.
"""

from __future__ import annotations

import random

from aog.world.generators.regions.base_region import BaseRegion
from aog.world.generators.regions.cave_region import CaveRegion
from aog.world.generators.regions.cell_block_region import CellBlockRegion
from aog.world.generators.regions.chamber_cluster_region import ChamberClusterRegion
from aog.world.generators.regions.maze_court_region import MazeCourtRegion
from aog.world.generators.regions.pillar_hall_region import PillarHallRegion
from aog.world.generators.regions.ring_region import RingRegion
from aog.world.generators.regions.ruins_region import RuinsRegion

REPEAT_FACTOR = 0.25


class RegionRegistry:
    def __init__(self) -> None:
        self.regions: tuple[BaseRegion, ...] = (
            ChamberClusterRegion(),
            CaveRegion(),
            PillarHallRegion(),
            RuinsRegion(),
            CellBlockRegion(),
            MazeCourtRegion(),
            RingRegion(),
        )

    def deal(
        self, rng: random.Random, count: int, allowed: tuple[str, ...] = ()
    ) -> list[BaseRegion]:
        """Pick count regions, making repeats unlikely; allowed names limit the choice."""
        weights = [
            float(region.weight) if not allowed or region.name in allowed else 0.0
            for region in self.regions
        ]
        dealt: list[BaseRegion] = []
        for _ in range(count):
            index = rng.choices(range(len(self.regions)), weights)[0]
            weights[index] *= REPEAT_FACTOR
            dealt.append(self.regions[index])
        return dealt
