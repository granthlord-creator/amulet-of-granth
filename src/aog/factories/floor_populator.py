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
    Scenes have brought their own cast by then, and loose loot goes where LootSpotChooser says.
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
from aog.factories.loot_spot_chooser import LootSpotChooser
from aog.factories.monster_factory import MonsterFactory
from aog.factories.scene_director import StagedCast
from aog.factories.twin_linker import TwinLinker

LOOT_PER_FLOOR = 2
VAULT_LOOT_CHANCE = 0.6
FAR_DISTANCE = 20
LEAST_SHARE = 0.5
ALONE_PER_FLOOR = ("goblin_pickpocket",)


class FloorPopulator:
    def __init__(
        self, content: ContentRegistry, monsters: MonsterFactory, loot: LootFactory
    ) -> None:
        self._content = content
        self._monsters = monsters
        self._loot = loot
        self._chooser = LootSpotChooser()

    def populate(
        self,
        floor_state: FloorState,
        floor: int,
        size: int,
        monsters: tuple[WeightedKey, ...],
        specials: list[str],
        rng: random.Random,
        treasures: tuple[str, ...] = (),
        staged: StagedCast | None = None,
    ) -> list[list[Entity]]:
        """Fill the floor; returns its monsters in the groups they arrived in."""
        game_map = floor_state.game_map
        dist = game_map.distances_from(*game_map.start)
        staged = staged or StagedCast()
        mask = game_map.common & (dist >= FAR_DISTANCE) & (dist < 10**8)
        far = [(int(x), int(y)) for x, y in zip(*np.nonzero(mask))]
        far = [p for p in far if p != game_map.stairs_down and p != game_map.stairs_up]
        rng.shuffle(far)
        taken = {monster.position.point for monster in floor_state.monsters}
        scale = min(1.15, max(0.9, np.count_nonzero(game_map.walkable) / 1100))
        count = round(size * scale)
        crowd = Counter(staged.kinds)
        ordinary = round(count * LEAST_SHARE) - staged.settlers
        goal = max(count, crowd.total() + ordinary)
        specials = [
            key for key in specials if key not in ALONE_PER_FLOOR or key not in staged.kinds
        ]
        groups: list[list[Entity]] = []
        guests = self._seat_guests(floor_state, taken, dist)
        crowd.update(m.monster.kind for group in guests for m in group)
        for special in specials:
            if far:
                point = far[rng.randrange(len(far))]
                groups.append(self._spawn(floor_state, special, point, taken, dist))
                crowd.update(m.monster.kind for m in groups[-1])
        for point in game_map.monster_spots + far:
            if len(groups) >= len(game_map.monster_spots) and crowd.total() >= goal:
                break
            key = self._pick(monsters, crowd, rng)
            groups.append(self._spawn(floor_state, key, point, taken, dist))
            crowd.update(m.monster.kind for m in groups[-1])
        spots = self._loot_spots(floor_state, far[count:], taken, rng)
        for treasure in treasures:
            self._put(floor_state, spots.pop(), treasure)
        self._place_loot(floor_state, floor, rng, spots, staged.consumables)
        return groups + guests

    def _seat_guests(
        self, floor_state: FloorState, taken: set[Point], dist: np.ndarray
    ) -> list[list[Entity]]:
        """Set-piece rooms name some of their monsters, and a crooked lid always hides a ghoul."""
        game_map = floor_state.game_map
        lair_kind = next(k for k, m in self._content.monsters.items() if m.lair)
        seated = [(point, lair_kind) for point in game_map.lair_spots] + game_map.guest_spots
        return [self._spawn(floor_state, key, point, taken, dist) for point, key in seated]

    def _loot_spots(
        self,
        floor_state: FloorState,
        open_ground: list[Point],
        taken: set[Point],
        rng: random.Random,
    ) -> list[Point]:
        """Where loot may lie, last place first: in coffins if there are any, or on the ground."""
        game_map = floor_state.game_map
        asleep = {m.position.point for m in floor_state.monsters}
        closed = [p for p in floor_state.coffins if p not in asleep and not game_map.reserved[p]]
        ground = [p for p in open_ground if p not in taken]
        return [
            place
            for places in (ground, closed)
            for place in self._chooser.order(game_map, places, rng)
        ]

    @staticmethod
    def _put(floor_state: FloorState, point: Point, key: str) -> None:
        home = floor_state.coffins if point in floor_state.coffins else floor_state.items
        home[point] = key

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
        key: str,
        point: Point,
        taken: set[Point],
        dist: np.ndarray,
    ) -> list[Entity]:
        group: list[Entity] = []
        for member in self._content.group_members(key):
            if self._content.monsters[member].lair:
                free = self._free_coffin(floor_state, point, taken, dist)
            else:
                free = self._free_near(floor_state, point, taken, dist)
            if free is not None:
                taken.add(free)
                eid = len(floor_state.monsters) + 1
                group.append(self._monsters.create(member, free, eid))
                floor_state.monsters.append(group[-1])
        TwinLinker.link(group)
        return group

    @staticmethod
    def _free_coffin(
        floor_state: FloorState, point: Point, taken: set[Point], dist: np.ndarray
    ) -> Point | None:
        """The nearest coffin without a sleeper that is not right beside the stairs."""
        spots = [
            (x, y)
            for x, y in floor_state.coffins
            if (x, y) not in taken
            and not floor_state.game_map.reserved[x, y]
            and dist[x - 1 : x + 2, y - 1 : y + 2].min() >= NEAR_DISTANCE
        ]
        x, y = point
        return min(spots, key=lambda p: ((p[0] - x) ** 2 + (p[1] - y) ** 2, p), default=None)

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
                        and game_map.common[p]
                        and p not in taken
                        and dist[p] >= NEAR_DISTANCE
                        and p != game_map.stairs_down
                        and p != game_map.stairs_up
                    ):
                        return p
        return None

    def _place_loot(
        self,
        floor_state: FloorState,
        floor: int,
        rng: random.Random,
        spots: list[Point],
        staged: int,
    ) -> None:
        """Potions and scrolls that lie in scenes are part of the floor's usual number."""
        for key, fixed_floor in self._content.fixed_loot.items():
            if fixed_floor == floor and spots:
                floor_state.items[spots.pop()] = key
        for point in floor_state.game_map.loot_spots:
            if rng.random() < VAULT_LOOT_CHANCE:
                floor_state.items[point] = self._loot.random_gear(floor, rng)
        for _ in range(LOOT_PER_FLOOR):
            if spots:
                self._put(floor_state, spots.pop(), self._loot.random_gear(floor, rng))
        for _ in range(max(0, self._content.consumables_per_floor - staged)):
            found = self._loot.random_consumable(floor, rng)
            if found is not None and spots:
                self._put(floor_state, spots.pop(), found)
