"""
Classes or Structs:
    PastimeAssigner: Decides what every monster on a new floor is doing.

Purpose:
    This module spreads sleepers, patrols, workers and arguments over a floor.
    Groups share one pastime, so a pack sleeps or patrols together.
    Guards of a vault stay near their treasure instead of wandering off.

Description:
    PastimeAssigner is a Factory step that DungeonFactory runs after the FloorPopulator.
    It draws from its own random stream, so the floor and its loot stay the same without it.
    Patrol routes are found here once with PathFinder and avoid the stairs and the arrival point.
"""

from __future__ import annotations

import random

import numpy as np

from aog.ai.path_finder import PathFinder
from aog.content.constants import ARGUING, GUARDING, PATROLLING, SLEEPING, WORKING
from aog.content.content_registry import ContentRegistry
from aog.core.types import Point
from aog.ecs.entity import Entity
from aog.ecs.floor_state import FloorState
from aog.factories.constants import NEAR_DISTANCE, PASTIME_WEIGHTS

DIRECTIONS: tuple[Point, ...] = tuple(
    (dx, dy) for dx in (-1, 0, 1) for dy in (-1, 0, 1) if (dx, dy) != (0, 0)
)
PATROL_MIN, PATROL_MAX = 8, 20
MAX_ROUTE = 40
ROUTE_TRIES = 8


class PastimeAssigner:
    def __init__(self, content: ContentRegistry) -> None:
        self._content = content

    def assign(
        self, floor_state: FloorState, groups: list[list[Entity]], rng: random.Random
    ) -> None:
        ground = self._open_ground(floor_state)
        waiting = [group for group in groups if group]
        while waiting:
            group = waiting.pop(0)
            allowed = self._allowed(floor_state, group)
            kinds = [kind for kind in PASTIME_WEIGHTS if kind in allowed]
            kind = rng.choices(kinds, [PASTIME_WEIGHTS[k] for k in kinds])[0]
            if kind == ARGUING:
                self._pair_up(floor_state, group[0], waiting, ground, rng)
            elif kind == PATROLLING:
                self._send_out(group, ground, rng)
            else:
                facing = rng.choice(DIRECTIONS)
                for monster in group:
                    pastime = monster.monster.pastime
                    pastime.kind = kind
                    pastime.facing = facing if kind == WORKING else (0, 0)

    @staticmethod
    def _open_ground(floor_state: FloorState) -> np.ndarray:
        """Tiles a busy monster may use: away from the arrival point and off the stairs."""
        game_map = floor_state.game_map
        ground = game_map.walkable & (game_map.distances_from(*game_map.start) >= NEAR_DISTANCE)
        for stairs in (game_map.stairs_down, game_map.stairs_up):
            if stairs is not None:
                ground[stairs] = False
        return ground

    def _allowed(self, floor_state: FloorState, group: list[Entity]) -> set[str]:
        if any(self._content.monsters[m.monster.kind].lair for m in group):
            return {SLEEPING}
        allowed = {GUARDING, *PASTIME_WEIGHTS}
        for monster in group:
            allowed &= {GUARDING, *self._content.monsters[monster.monster.kind].pastimes}
        if len(group) > 1:
            allowed.discard(ARGUING)
        if any(m.position.point in floor_state.game_map.monster_spots for m in group):
            allowed -= {ARGUING, PATROLLING}
        return allowed

    def _send_out(self, group: list[Entity], ground: np.ndarray, rng: random.Random) -> None:
        """Give the whole group one goal; without a good one they stand guard."""
        x, y = group[0].position.point
        spots = [(int(a), int(b)) for a, b in zip(*np.nonzero(ground))]
        spots = [p for p in spots if PATROL_MIN <= max(abs(p[0] - x), abs(p[1] - y)) <= PATROL_MAX]
        for _ in range(ROUTE_TRIES if spots else 0):
            goal = rng.choice(spots)
            path = PathFinder.path(ground, (x, y), goal)
            if not path or len(path) > MAX_ROUTE:
                continue
            for monster in group:
                start = monster.position.point
                route = (start, *PathFinder.path(ground, start, goal))
                if len(route) > 1:
                    monster.monster.pastime.kind = PATROLLING
                    monster.monster.pastime.route = route
            return

    def _pair_up(
        self,
        floor_state: FloorState,
        first: Entity,
        waiting: list[list[Entity]],
        ground: np.ndarray,
        rng: random.Random,
    ) -> None:
        """Bring the nearest talkative loner over; without one the monster stands guard."""
        loners = [g for g in waiting if ARGUING in self._allowed(floor_state, g)]
        taken = {m.position.point for m in floor_state.monsters}
        x, y = first.position.point
        free = [(x + dx, y + dy) for dx, dy in DIRECTIONS]
        free = [
            p
            for p in free
            if floor_state.game_map.in_bounds(*p) and ground[p] and p not in taken
        ]
        if not loners or not free:
            return
        group = min(loners, key=lambda g: (g[0].position.distance_to(first.position), g[0].eid))
        waiting.remove(group)
        second = group[0]
        second.position.move_to(*rng.choice(free))
        kinds = (first.monster.kind, second.monster.kind)
        scripts = [i for i, s in enumerate(self._content.arguments) if s.suits(*kinds)]
        script = rng.choice(scripts)
        for monster, partner in ((first, second), (second, first)):
            pastime = monster.monster.pastime
            pastime.kind, pastime.partner, pastime.script = ARGUING, partner.eid, script
