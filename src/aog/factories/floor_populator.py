"""
Classes or Structs:
    FloorPopulator: Fills a freshly generated floor with monsters and loot.

Purpose:
    This module decides what lives on each floor and what lies on the ground.
    Monster counts grow slowly with depth, packs count towards them and loot stays scarce.
    Fixed uniques such as the Warden's Horned Helm always appear on their floor.

Description:
    FloorPopulator places specials first, then vault guards, then single monsters up to the size.
    Kinds that are already common become less likely, which keeps every floor varied.
    Loot comes from vault treasure spots, a few random items and a few random consumables.
"""

from __future__ import annotations

import random
from collections import Counter

import numpy as np

from aog.content.content_registry import ContentRegistry
from aog.content.floor_spec import WeightedKey
from aog.core.types import Point
from aog.ecs.entity import Entity
from aog.ecs.floor_state import FloorState
from aog.factories.constants import NEAR_DISTANCE
from aog.factories.loot_factory import LootFactory
from aog.factories.monster_factory import MonsterFactory

LOOT_PER_FLOOR = 2
VAULT_LOOT_CHANCE = 0.6
FAR_DISTANCE = 20


class FloorPopulator:
    def __init__(
        self, content: ContentRegistry, monsters: MonsterFactory, loot: LootFactory
    ) -> None:
        self._content = content
        self._monsters = monsters
        self._loot = loot

    def populate(
        self,
        floor_state: FloorState,
        floor: int,
        size: int,
        monsters: tuple[WeightedKey, ...],
        specials: list[str],
        rng: random.Random,
    ) -> list[list[Entity]]:
        """Fill the floor; returns its monsters in the groups they arrived in."""
        game_map = floor_state.game_map
        dist = game_map.distances_from(*game_map.start)
        mask = game_map.walkable & (dist >= FAR_DISTANCE) & (dist < 10**8)
        far = [(int(x), int(y)) for x, y in zip(*np.nonzero(mask))]
        far = [p for p in far if p != game_map.stairs_down and p != game_map.stairs_up]
        rng.shuffle(far)
        taken: set[Point] = set()
        scale = min(1.15, max(0.9, np.count_nonzero(game_map.walkable) / 1100))
        count = round(size * scale)
        crowd: Counter[str] = Counter()
        groups: list[list[Entity]] = []
        for special in specials:
            if far:
                point = far[rng.randrange(len(far))]
                groups.append(self._spawn(floor_state, floor, special, point, taken, dist))
                crowd.update(m.monster.kind for m in groups[-1])
        for point in game_map.monster_spots + far:
            if len(groups) >= len(game_map.monster_spots) and crowd.total() >= count:
                break
            key = self._pick(monsters, crowd, rng)
            groups.append(self._spawn(floor_state, floor, key, point, taken, dist))
            crowd.update(m.monster.kind for m in groups[-1])
        self._place_loot(floor_state, floor, rng, [p for p in far[count:] if p not in taken])
        return groups

    @staticmethod
    def _pick(
        monsters: tuple[WeightedKey, ...], crowd: Counter[str], rng: random.Random
    ) -> str:
        """Draw a kind, favouring those the floor has few of, so no kind takes over by luck."""
        weights = [m.weight / (1 + crowd[m.key]) for m in monsters]
        return rng.choices([m.key for m in monsters], weights)[0]

    def _spawn(
        self,
        floor_state: FloorState,
        floor: int,
        key: str,
        point: Point,
        taken: set[Point],
        dist: np.ndarray,
    ) -> list[Entity]:
        group: list[Entity] = []
        for member in self._content.group_members(key):
            free = self._free_near(floor_state, point, taken, dist)
            if free is not None:
                taken.add(free)
                eid = len(floor_state.monsters) + 1
                group.append(self._monsters.create(member, floor, free, eid))
                floor_state.monsters.append(group[-1])
        return group

    @staticmethod
    def _free_near(
        floor_state: FloorState, point: Point, taken: set[Point], dist: np.ndarray
    ) -> Point | None:
        game_map = floor_state.game_map
        x, y = point
        for radius in range(0, 4):
            for dx in range(-radius, radius + 1):
                for dy in range(-radius, radius + 1):
                    p = (x + dx, y + dy)
                    if (
                        game_map.in_bounds(*p)
                        and game_map.walkable[p]
                        and p not in taken
                        and dist[p] >= NEAR_DISTANCE
                        and p != game_map.stairs_down
                        and p != game_map.stairs_up
                    ):
                        return p
        return None

    def _place_loot(
        self, floor_state: FloorState, floor: int, rng: random.Random, spots: list[Point]
    ) -> None:
        for key, fixed_floor in self._content.fixed_loot.items():
            if fixed_floor == floor and spots:
                floor_state.items[spots.pop()] = key
        for point in floor_state.game_map.loot_spots:
            if rng.random() < VAULT_LOOT_CHANCE:
                floor_state.items[point] = self._loot.random_gear(floor, rng)
        for _ in range(LOOT_PER_FLOOR):
            if spots:
                floor_state.items[spots.pop()] = self._loot.random_gear(floor, rng)
        for _ in range(self._content.consumables_per_floor):
            if spots:
                floor_state.items[spots.pop()] = self._loot.random_consumable(floor, rng)
