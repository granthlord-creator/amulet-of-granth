"""
Classes or Structs:
    EncounterPlanner: Decides which ordinary and special monsters one floor of a run may hold.

Purpose:
    This module keeps every run different, so nobody can learn what waits on which floor.
    Ordinary monsters first show up a floor earlier or later than usual, decided anew for each run.
    Special monsters are drawn at random on every floor instead of following a schedule.

Description:
    EncounterPlanner is a Strategy that the DungeonFactory uses before it fills a floor.
    Each ordinary kind gets one shift per run from its own derived random stream.
    Specials come from the SpecialTable, and one kind appears at most once per floor.
"""

from __future__ import annotations

import random

from aog.concurrency.seeded_rng import derive_rng
from aog.content.content_registry import ContentRegistry
from aog.content.floor_spec import WeightedKey
from aog.content.special_spawns import SpecialSpawn

ARRIVAL_SHIFTS = (-1, 0, 1)


class EncounterPlanner:
    def __init__(self, content: ContentRegistry) -> None:
        self._content = content

    def ordinary(self, seed: int, floor: int) -> tuple[WeightedKey, ...]:
        """The floor's monsters, with each kind read from its shifted neighbour floor."""
        floors = self._content.floors
        biome = floors[floor - 1].biome
        if floors[floor - 1].boss:
            return ()
        plain = (n for n, spec in enumerate(floors, start=1) if not spec.boss)
        numbers = [n for n in plain if floors[n - 1].biome == biome]
        found: list[WeightedKey] = []
        for key in dict.fromkeys(m.key for n in numbers for m in floors[n - 1].monsters):
            shift = derive_rng(seed, f"arrival:{key}").choice(ARRIVAL_SHIFTS)
            source = min(max(floor - shift, numbers[0]), numbers[-1])
            found += [m for m in floors[source - 1].monsters if m.key == key]
        return tuple(found)

    def specials(self, floor: int, rng: random.Random) -> list[str]:
        """Draw the floor's special monsters and packs."""
        table = self._content.specials
        weights = [spawn.weight_on(floor, table.fade) for spawn in table.spawns]
        chosen: dict[str, str] = {}
        for _ in range(table.draws):
            if rng.random() >= table.chance_per_draw(floor):
                continue
            spawn = rng.choices(table.spawns, weights)[0]
            if floor >= spawn.first_floor and spawn.key not in chosen:
                chosen[spawn.key] = self._size(spawn, floor, rng)
        return list(chosen.values())

    def _size(self, spawn: SpecialSpawn, floor: int, rng: random.Random) -> str:
        """Pick the larger version of a pack more often the deeper it is met."""
        past_common = floor - spawn.common_floor
        if spawn.deep_key and rng.random() < past_common / self._content.specials.deep_span:
            return spawn.deep_key
        return spawn.key
