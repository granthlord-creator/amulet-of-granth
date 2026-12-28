"""
Classes or Structs:
    EchoSteps: Moves and fights of an Echo that decides for itself instead of repeating a turn.

Purpose:
    This module lets some class Echoes walk, run and strike on their own.
    The Rogue's Echo runs to a tile, the Alchemist's flask walks to enemies and others fight on.
    Sharing these few steps keeps the class files short and their Echoes alike.

Description:
    All methods change only the Echo's body and must run inside an EchoScope.
    An Echo never blocks a tile, but it walks around walls and living enemies.
    Choices depend on distance and entity numbers alone, so a replay repeats them exactly.
"""

from __future__ import annotations

from aog.ai.path_finder import PathFinder
from aog.core.base_event import BaseEvent
from aog.core.types import Point
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.events.entity_moved_event import EntityMovedEvent
from aog.systems.abilities.ability_targeting import AbilityTargeting
from aog.systems.combat_system import CombatSystem
from aog.systems.constants import SIGHT_RADIUS
from aog.systems.fov_system import FovSystem
from aog.systems.stats_system import StatsSystem


class EchoSteps:
    def __init__(self, combat: CombatSystem, stats: StatsSystem, fov: FovSystem) -> None:
        self._combat = combat
        self._stats = stats
        self._fov = fov

    def move(self, world: World, tile: Point, events: list[BaseEvent]) -> None:
        body = world.player
        if tile != body.position.point:
            events.append(EntityMovedEvent(body.eid, *body.position.point))
            body.position.move_to(*tile)
        self._fov.update(world)

    def approach(self, world: World, goal: Point, tiles: int, events: list[BaseEvent]) -> bool:
        """Walk up to this many tiles towards the goal; False when there is no way."""
        start = world.player.position.point
        others = [m.position.point for m in world.monsters() if m.position.point != goal]
        path = PathFinder.path(world.game_map.walkable, start, goal, others)[:tiles]
        while path and world.blocker_at(*path[-1]) not in (None, world.hero):
            path.pop()
        for tile in path:
            self.move(world, tile, events)
        return bool(path)

    def strike(self, world: World, events: list[BaseEvent]) -> bool:
        """Hit the weakest enemy next to the Echo; False when nobody is there."""
        near = AbilityTargeting.adjacent(world, world.player)
        if not near:
            return False
        target = min(near, key=lambda m: (m.health.hp, m.eid))
        self._combat.player_attack(world, world.player, target, events)
        return True

    def fight(self, world: World, events: list[BaseEvent]) -> int:
        """Strike an enemy in reach, else walk to the nearest one; returns the time it takes."""
        if self.strike(world, events):
            return self._stats.attack_time(world.player)
        foe = self.nearest(world)
        if foe is not None:
            self.approach(world, foe.position.point, 1, events)
        return self._stats.move_time(world.player)

    @staticmethod
    def nearest(world: World) -> Entity | None:
        return AbilityTargeting.nearest_visible(world, world.player, SIGHT_RADIUS)
