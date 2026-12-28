"""
Classes or Structs:
    ThemeAreaStager: Puts the inhabitants and the prize into a themed area.

Purpose:
    This module makes a themed area worth the detour.
    A small group that belongs there guards one piece of gear that is never plain.
    The group counts towards the floor's number, so the floor does not get more crowded.

Description:
    ThemeAreaStager runs after the scenes and before the FloorPopulator, like the SceneDirector.
    It closes the area afterwards, so other monsters, patrols and loose loot stay outside.
    It adds its monsters to the StagedCast, which the FloorPopulator already respects.
"""

from __future__ import annotations

import random

from aog.content.constants import GUARDING
from aog.core.types import Point
from aog.ecs.entity import Entity
from aog.ecs.floor_state import FloorState
from aog.factories.loot_factory import LootFactory
from aog.factories.monster_factory import MonsterFactory
from aog.factories.scene_director import StagedCast
from aog.factories.twin_linker import TwinLinker

SPREAD = 4


class ThemeAreaStager:
    def __init__(self, monsters: MonsterFactory, loot: LootFactory) -> None:
        self._monsters = monsters
        self._loot = loot

    def stage(
        self,
        floor_state: FloorState,
        floor: int,
        kinds: tuple[str, ...],
        staged: StagedCast,
        rng: random.Random,
    ) -> None:
        """Seat the group around one spot and lay the prize beside it."""
        game_map = floor_state.game_map
        used = {m.position.point for m in floor_state.monsters} | set(floor_state.items)
        kept = {*game_map.loot_spots, *game_map.monster_spots}
        kept |= {point for point, _ in game_map.guest_spots}
        free = [p for p in game_map.area_ground if p not in used and p not in kept]
        if not free:
            return
        centre = self._middle(free)
        near = sorted(free, key=lambda p: (max(abs(p[0] - centre[0]), abs(p[1] - centre[1])), p))
        floor_state.items[near.pop(0)] = self._loot.champion_gear(floor, rng)
        close = [p for p in near if max(abs(p[0] - centre[0]), abs(p[1] - centre[1])) <= SPREAD]
        rng.shuffle(close)
        group: list[Entity] = []
        for kind, point in zip(kinds, close or near):
            monster = self._monsters.create(kind, point, len(floor_state.monsters) + 1)
            monster.monster.pastime.kind = GUARDING
            floor_state.monsters.append(monster)
            staged.kinds[kind] += 1
            staged.settlers += 1
            group.append(monster)
        TwinLinker.link(group)
        for point in game_map.area_ground:
            game_map.reserved[point] = True

    @staticmethod
    def _middle(points: list[Point]) -> Point:
        """The free tile closest to the centre of the area."""
        x = sum(p[0] for p in points) / len(points)
        y = sum(p[1] for p in points) / len(points)
        return min(points, key=lambda p: ((p[0] - x) ** 2 + (p[1] - y) ** 2, p))
