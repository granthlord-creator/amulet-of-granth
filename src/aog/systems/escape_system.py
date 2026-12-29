"""
Classes or Structs:
    EscapeSystem: Moves a thief and its loot to the next floor.

Purpose:
    This module makes a successful theft a setback instead of a loss.
    The thief waits on the floor below, still carrying what it stole.
    The player can hunt it down there and get the item back.

Description:
    EscapeSystem copies the thief into the stored FloorState below and removes the original.
    Stored floors are shared between rewind snapshots, so a new FloorState replaces the old one.
    The new place is drawn from the world's own random stream, so replays stay exact.
"""

from __future__ import annotations

from aog.core.base_event import BaseEvent
from aog.core.types import Point
from aog.ecs.entity import Entity
from aog.ecs.floor_state import FloorState
from aog.ecs.state_copier import StateCopier
from aog.ecs.world import World
from aog.events.status_applied_event import StatusAppliedEvent

ARRIVAL_MIN, ARRIVAL_MAX = 16, 60


class EscapeSystem:
    @staticmethod
    def exit_of(world: World) -> Point | None:
        """The stairs a thief can use, or None when there is no floor to run to."""
        below = world.floor + 1
        if below not in world.floors or world.content.boss_on(below):
            return None
        return world.game_map.stairs_down

    @staticmethod
    def leave(world: World, thief: Entity, events: list[BaseEvent]) -> None:
        below = world.floors[world.floor + 1]
        twin = StateCopier.copy(thief)
        twin.eid = max((m.eid for m in below.monsters), default=0) + 1
        twin.position.move_to(*EscapeSystem._hideout(world, below))
        twin.energy.energy = 0
        twin.status.buffs.clear()
        twin.awareness.forget()
        twin.monster.brain.settle()
        twin.monster.pastime.settle()
        if twin.monster.champion is not None:
            twin.monster.champion.settle()
        world.floors[world.floor + 1] = FloorState(
            below.game_map,
            below.name,
            [*below.monsters, twin],
            below.items,
            below.coffins,
            below.altars,
        )
        thief.alive = False
        world.log(f"The {thief.name} escapes down the stairs with your item!", heard=True)
        events.append(StatusAppliedEvent(thief.eid, "escaped", 0))

    @staticmethod
    def _hideout(world: World, below: FloorState) -> Point:
        game_map = below.game_map
        dist = game_map.distances_from(*game_map.start)
        near = (dist >= ARRIVAL_MIN) & (dist <= ARRIVAL_MAX) & game_map.walkable
        taken = {m.position.point for m in below.monsters if m.alive}
        taken |= {p for p in (game_map.stairs_down, game_map.stairs_up) if p is not None}
        spots = [(int(x), int(y)) for x, y in zip(*near.nonzero())]
        return world.rng.choice([p for p in spots if p not in taken])
