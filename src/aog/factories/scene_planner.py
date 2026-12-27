"""
Classes or Structs:
    ScenePlanner: Decides which hand-made rooms each floor of a branch gets.

Purpose:
    This module spreads the stories over a run so that none is told twice.
    Most floors get one room, some get two and some get none, which keeps players guessing.
    A run only shows part of the collection, so the next one has something new.

Description:
    ScenePlanner is a stateless Service over the scenes of the ContentRegistry.
    It plans a whole branch at once from its own random stream, in a shuffled order of floors.
    The answer never depends on the order in which floors are built.
"""

from __future__ import annotations

from aog.concurrency.seeded_rng import derive_rng
from aog.content.content_registry import ContentRegistry
from aog.content.scene_template import SceneTemplate

COUNTS, COUNT_WEIGHTS = (0, 1, 2), (2, 5, 2)
SECOND_CROWD = 0.5


class ScenePlanner:
    def __init__(self, content: ContentRegistry) -> None:
        self._content = content

    def on_floor(self, seed: int, floor: int) -> tuple[SceneTemplate, ...]:
        return self.plan(seed, floor).get(floor, ())

    def plan(self, seed: int, floor: int) -> dict[int, tuple[SceneTemplate, ...]]:
        """The scenes of every floor in the branch that holds this floor."""
        content = self._content
        branch = content.biome_of(floor).branch
        numbers = content.branch_floors(floor)
        floors = [n for n in numbers if not content.floors[n - 1].boss]
        rng = derive_rng(seed, f"scenes:{branch}")
        rng.shuffle(floors)
        left = [scene for scene in content.scenes.values() if scene.branch == branch]
        planned: dict[int, tuple[SceneTemplate, ...]] = {}
        for number in floors:
            chosen: list[SceneTemplate] = []
            for _ in range(rng.choices(COUNTS, COUNT_WEIGHTS)[0]):
                room = SECOND_CROWD * content.floors[number - 1].size
                crowd = sum(scene.crowd for scene in chosen)
                pool = [
                    scene
                    for scene in left
                    if scene.fits(branch, number - numbers[0] + 1)
                    and (not chosen or crowd + scene.crowd <= room)
                ]
                if pool:
                    chosen.append(rng.choices(pool, [scene.weight for scene in pool])[0])
                    left.remove(chosen[-1])
            planned[number] = tuple(chosen)
        return planned
