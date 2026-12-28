"""
Classes or Structs:
    ChargeRules: Runs a monster straight into the hero, with no way to step aside.

Purpose:
    This module takes away the free turns that distance used to give the hero.
    A charge comes without a warning and always hits, so only a blocked way prevents it.
    It keeps every charging monster to the same rule.

Description:
    ChargeRules looks for a free line of any slant from the monster to the hero.
    A wall, furniture or anybody standing in between makes the charge impossible.
    Defense and shields of magic soften the hit, but dodging and blocking do not.
"""

from __future__ import annotations

from aog.core.base_event import BaseEvent
from aog.core.directions import toward
from aog.core.types import Point
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.events.entity_moved_event import EntityMovedEvent
from aog.events.status_applied_event import StatusAppliedEvent
from aog.systems.afflictions.affliction_system import AfflictionSystem
from aog.systems.charges.constants import CHARGE, CHARGE_PCT, CHARGE_REACH
from aog.systems.noise_system import NoiseSystem
from aog.systems.stats_system import StatsSystem
from aog.systems.traits.incoming_hit_rules import IncomingHitRules
from aog.world.line_of_fire import LineOfFire


class ChargeRules:
    def __init__(self, stats: StatsSystem, afflictions: AfflictionSystem) -> None:
        self._stats = stats
        self._afflictions = afflictions

    @staticmethod
    def landing(world: World, monster: Entity) -> Point | None:
        """The tile next to the hero where the run ends, or nothing without a free way."""
        start, hero = monster.position.point, world.player.position.point
        if not 2 <= monster.position.distance_to(world.player.position) <= CHARGE_REACH:
            return None
        path = LineOfFire.trace(world.game_map, start, hero, CHARGE_REACH)
        if hero not in path:
            return None
        way = path[: path.index(hero)]
        free = all(world.game_map.walkable[t] and world.blocker_at(*t) is None for t in way)
        return way[-1] if free else None

    def run(
        self, world: World, monster: Entity, landing: Point, events: list[BaseEvent]
    ) -> None:
        assert monster.monster is not None
        hero = world.player
        events.append(StatusAppliedEvent(monster.eid, CHARGE, 0))
        events.append(EntityMovedEvent(monster.eid, *monster.position.point))
        monster.position.move_to(*landing)
        monster.monster.brain.facing = toward(landing, hero.position.point)
        NoiseSystem.ring(world, hero.position.point, events)
        raw = max(1, monster.combat.base_attack * CHARGE_PCT // 100)
        power = IncomingHitRules.blow(raw, "", self._stats.derive(hero))
        dealt = self._afflictions.harm(world, monster, hero, power, events, "Charge")
        world.log(f"The {monster.name} charges into you for {dealt}!", heard=True)
