"""
Classes or Structs:
    StagedCast: What the scenes of a floor already brought with them.
    SceneDirector: Puts the monsters and the loot of every scene in their places.

Purpose:
    This module makes each hand-made room look the way its writer drew it.
    Monsters stand, sleep, watch and talk where the story wants them, and never by chance.
    The rest of the floor learns what is already there, so it does not get overcrowded.

Description:
    SceneDirector is a Factory step that DungeonFactory runs before the FloorPopulator.
    It reads the cells of each PlacedScene and fills pastimes, items and coffins from its roles.
    It uses its own random stream, which only decides which items and coffins are chosen.
"""

from __future__ import annotations

import random
from collections import Counter, defaultdict
from dataclasses import dataclass, field

import numpy as np

from aog.ai.path_finder import PathFinder
from aog.content.constants import ARGUING, PATROLLING, SLEEPING
from aog.content.content_registry import ContentRegistry
from aog.content.scene_template import CENTRE, CONSUMABLE, GEAR, LAIR, RANKED, SceneRole
from aog.core.types import Point
from aog.ecs.entity import Entity
from aog.ecs.floor_state import FloorState
from aog.factories.loot_factory import LootFactory
from aog.factories.monster_factory import MonsterFactory
from aog.world.placed_scene import PlacedScene
from aog.world.prop_type import PropType

LOOKS: dict[str, Point] = {"n": (0, -1), "s": (0, 1)}
LONGEST_ROUND = 40


@dataclass(slots=True)
class StagedCast:
    kinds: Counter[str] = field(default_factory=Counter)
    consumables: int = 0
    settlers: int = 0
    leader: Entity | None = None


class SceneDirector:
    def __init__(
        self, content: ContentRegistry, monsters: MonsterFactory, loot: LootFactory
    ) -> None:
        self._monsters = monsters
        self._loot = loot
        self._lair_kind = next(key for key, m in content.monsters.items() if m.lair)

    def stage(self, floor_state: FloorState, floor: int, rng: random.Random) -> StagedCast:
        """Fill every scene of the floor."""
        staged = StagedCast()
        for scene in floor_state.game_map.scenes:
            self._seat(floor_state, scene, staged)
            self._lay_out(floor_state, scene, floor, staged, rng)
        return staged

    def _seat(self, floor_state: FloorState, scene: PlacedScene, staged: StagedCast) -> None:
        marks: dict[str, list[Point]] = defaultdict(list)
        for point, cell in scene.cells():
            marks[cell].append(point)
        talkers: list[Entity] = []
        for mark, role in sorted(scene.template.cast.items()):
            for point in marks[mark]:
                monster = self._spawn(floor_state, role.kind, point, staged)
                self._direct(floor_state, scene, monster, role)
                if role.pastime == ARGUING:
                    talkers.append(monster)
                if role.leader:
                    staged.leader = monster
        for point in marks[LAIR]:
            self._spawn(floor_state, self._lair_kind, point, staged).monster.pastime.kind = SLEEPING
        if len(talkers) == 2:
            for one, other in (talkers, talkers[::-1]):
                one.monster.pastime.partner = other.eid
                one.monster.pastime.script = scene.template.script

    def _spawn(
        self, floor_state: FloorState, kind: str, point: Point, staged: StagedCast
    ) -> Entity:
        monster = self._monsters.create(kind, point, len(floor_state.monsters) + 1)
        floor_state.monsters.append(monster)
        staged.kinds[kind] += 1
        return monster

    def _direct(
        self, floor_state: FloorState, scene: PlacedScene, monster: Entity, role: SceneRole
    ) -> None:
        pastime = monster.monster.pastime
        if role.pastime == PATROLLING:
            route = self._round(floor_state, scene, monster.position.point)
            if len(route) > 1:
                pastime.kind, pastime.route = PATROLLING, route
            return
        pastime.kind = role.pastime
        if role.look == CENTRE:
            pastime.facing = self._toward(monster.position.point, scene.centre)
        elif role.look:
            pastime.facing = LOOKS[role.look]

    @staticmethod
    def _toward(point: Point, goal: tuple[float, float]) -> Point:
        """The nearest of the eight directions that points at the goal."""
        dx, dy = goal[0] - point[0], goal[1] - point[1]
        across = 0 if 2 * abs(dx) < abs(dy) else (dx > 0) - (dx < 0)
        down = 0 if 2 * abs(dy) < abs(dx) else (dy > 0) - (dy < 0)
        return across, down

    @staticmethod
    def _round(floor_state: FloorState, scene: PlacedScene, start: Point) -> tuple[Point, ...]:
        """A walk from here to the far end of the room, without leaving it."""
        game_map = floor_state.game_map
        ground = np.zeros_like(game_map.walkable)
        ground[scene.area] = game_map.walkable[scene.area]
        for monster in floor_state.monsters:
            if monster.position.point != start:
                ground[monster.position.point] = False
        reach = game_map.distances_from(*start)
        spots = [(int(x), int(y)) for x, y in np.argwhere(ground & (reach < LONGEST_ROUND * 2))]
        for goal in sorted(spots, key=lambda p: (-reach[p], p)):
            path = PathFinder.path(ground, start, goal)
            if path and len(path) < LONGEST_ROUND:
                return (start, *path)
        return (start,)

    def _lay_out(
        self,
        floor_state: FloorState,
        scene: PlacedScene,
        floor: int,
        staged: StagedCast,
        rng: random.Random,
    ) -> None:
        for point, cell in scene.cells():
            if cell == GEAR:
                floor_state.items[point] = self._loot.random_gear(floor, rng)
            elif cell == RANKED:
                floor_state.items[point] = self._loot.champion_gear(floor, rng)
            elif cell == CONSUMABLE:
                floor_state.items[point] = self._consumable(floor, rng)
                staged.consumables += 1
        asleep = {monster.position.point for monster in floor_state.monsters}
        prop = floor_state.game_map.prop
        closed = [p for p, _ in scene.cells() if prop[p] == PropType.COFFIN and p not in asleep]
        for point in rng.sample(closed, min(scene.template.coffin_items, len(closed))):
            floor_state.coffins[point] = self._loot.random_gear(floor, rng)

    def _consumable(self, floor: int, rng: random.Random) -> str:
        """A room always shows what it promises, so roll until something turns up."""
        found = None
        while found is None:
            found = self._loot.random_consumable(floor, rng)
        return found
